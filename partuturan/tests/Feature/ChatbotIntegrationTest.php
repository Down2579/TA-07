<?php

namespace Tests\Feature;

use App\Models\Conversation;
use App\Models\Message;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\Client\Request as HttpClientRequest;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class ChatbotIntegrationTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();

        config()->set('services.tuturin.base_url', 'http://127.0.0.1:8000');
        config()->set('services.tuturin.service_token', 'test-secret-token');
        config()->set('services.tuturin.timeout', 30);
    }

    public function test_guest_can_chat_across_turns_via_session_without_saving_to_database(): void
    {
        $turn = 0;

        Http::fake(function (HttpClientRequest $request) use (&$turn) {
            $turn++;
            $body = $request->data();

            return Http::response([
                'conversation_id' => $body['conversation_id'],
                'turn_id' => $body['turn_id'],
                'version' => $turn,
                'result' => [
                    'success' => true,
                    'status' => 'COMPLETED',
                    'question' => $body['question'],
                    'message' => "Jawaban ke-{$turn}",
                    'answer' => "Jawaban ke-{$turn}",
                    'metadata' => ['pipeline' => 'test'],
                ],
            ], 200);
        });

        $first = $this->postJson(route('chat.send'), [
            'message' => 'Apa hubungan Rini dengan Budi?',
        ]);

        $first->assertOk()
            ->assertJson([
                'success' => true,
                'conversation_id' => null,
                'answer' => 'Jawaban ke-1',
            ]);

        $second = $this->postJson(route('chat.send'), [
            'message' => 'Mengapa?',
        ]);

        $second->assertOk()
            ->assertJson([
                'success' => true,
                'conversation_id' => null,
                'answer' => 'Jawaban ke-2',
            ]);

        Http::assertSentCount(2);
        $recorded = Http::recorded();

        $firstPayload = $recorded[0][0]->data();
        $secondPayload = $recorded[1][0]->data();

        $this->assertSame(0, $firstPayload['expected_version']);
        $this->assertSame(1, $secondPayload['expected_version']);
        $this->assertSame($firstPayload['conversation_id'], $secondPayload['conversation_id']);
        $this->assertStringStartsWith('guest-', $recorded[0][0]->header('X-TuturIn-User-ID')[0]);
        $this->assertSame('Bearer test-secret-token', $recorded[0][0]->header('Authorization')[0]);

        $this->assertSame(0, Conversation::count());
        $this->assertSame(0, Message::count());
    }

    public function test_guest_reset_starts_a_fresh_backend_conversation(): void
    {
        Http::fake(function (HttpClientRequest $request) {
            $body = $request->data();

            return Http::response([
                'conversation_id' => $body['conversation_id'],
                'turn_id' => $body['turn_id'],
                'version' => $body['expected_version'] + 1,
                'result' => [
                    'success' => true,
                    'status' => 'COMPLETED',
                    'question' => $body['question'],
                    'message' => 'Ok',
                    'answer' => 'Ok',
                    'metadata' => ['pipeline' => 'test'],
                ],
            ], 200);
        });

        $this->postJson(route('chat.send'), ['message' => 'Pertanyaan awal'])->assertOk();
        $this->postJson(route('chat.reset'))->assertOk();
        $this->postJson(route('chat.send'), ['message' => 'Pertanyaan baru'])->assertOk();

        $recorded = Http::recorded();
        $this->assertNotSame(
            $recorded[0][0]->data()['conversation_id'],
            $recorded[1][0]->data()['conversation_id']
        );
        $this->assertSame(0, $recorded[1][0]->data()['expected_version']);
    }

    public function test_guest_requests_are_throttled(): void
    {
        Http::fake([
            '127.0.0.1:8000/*' => Http::response([
                'conversation_id' => 'c',
                'turn_id' => '00000000-0000-4000-8000-000000000001',
                'version' => 1,
                'result' => [
                    'success' => true,
                    'status' => 'COMPLETED',
                    'question' => 'q',
                    'message' => 'ok',
                    'answer' => 'ok',
                    'metadata' => ['pipeline' => 'test'],
                ],
            ], 200),
        ]);

        for ($i = 0; $i < 10; $i++) {
            $this->postJson(route('chat.send'), ['message' => "Pertanyaan {$i}"])->assertOk();
        }

        $this->postJson(route('chat.send'), ['message' => 'Ke-11'])
            ->assertStatus(429);
    }

    public function test_authenticated_user_persists_messages_version_and_clarification(): void
    {
        $user = User::factory()->create();

        Http::fakeSequence()
            ->push([
                'conversation_id' => 'ignored',
                'turn_id' => '00000000-0000-4000-8000-000000000001',
                'version' => 1,
                'result' => [
                    'success' => true,
                    'status' => 'ENTITY_AMBIGUOUS',
                    'question' => 'Apa hubungan Andi dengan Budi?',
                    'message' => 'Pilih Andi yang dimaksud.',
                    'answer' => 'Pilih Andi yang dimaksud.',
                    'metadata' => ['pipeline' => 'test'],
                    'clarification' => [
                        'required' => true,
                        'reason' => 'DUPLICATE_PERSON_NAME',
                        'role' => 'ego',
                        'cancel_supported' => true,
                        'options' => [
                            [
                                'choice' => 1,
                                'name' => 'Andi Manurung',
                                'gender' => 'Laki-laki',
                                'marga' => 'Manurung',
                                'generasi' => 3,
                            ],
                        ],
                    ],
                ],
            ], 200)
            ->push([
                'conversation_id' => 'ignored',
                'turn_id' => '00000000-0000-4000-8000-000000000002',
                'version' => 2,
                'result' => [
                    'success' => true,
                    'status' => 'COMPLETED',
                    'question' => '1',
                    'message' => 'Andi menyapa Budi sebagai Lae.',
                    'answer' => 'Andi menyapa Budi sebagai Lae.',
                    'metadata' => ['pipeline' => 'test'],
                ],
            ], 200);

        $first = $this->actingAs($user)->postJson(route('chat.send'), [
            'message' => 'Apa hubungan Andi dengan Budi?',
        ]);

        $first->assertOk()
            ->assertJson([
                'success' => true,
                'answer' => 'Pilih Andi yang dimaksud.',
                'status' => 'ENTITY_AMBIGUOUS',
                'clarification' => [
                    'required' => true,
                    'cancel_supported' => true,
                    'options' => [
                        ['choice' => 1, 'name' => 'Andi Manurung'],
                    ],
                ],
            ]);

        $conversationId = $first->json('conversation_id');
        $this->assertNotNull($conversationId);

        $second = $this->actingAs($user)->postJson(route('chat.send'), [
            'conversation_id' => $conversationId,
            'message' => '1',
        ]);

        $second->assertOk()
            ->assertJson([
                'success' => true,
                'conversation_id' => $conversationId,
                'answer' => 'Andi menyapa Budi sebagai Lae.',
            ]);

        $conversation = Conversation::findOrFail($conversationId);
        $this->assertSame(2, $conversation->backend_version);
        $this->assertNotNull($conversation->external_conversation_id);
        $this->assertSame(4, $conversation->messages()->count());
    }
}
