<?php

namespace App\Http\Controllers;

use App\Models\Conversation;
use App\Services\TuturInApiClient;
use App\Services\TuturInApiException;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Str;

class ChatbotController extends Controller
{
    private const SESSION_GUEST_OWNER_KEY = 'tuturin_guest_owner_id';
    private const SESSION_GUEST_CONVERSATION_KEY = 'tuturin_guest_conversation_id';
    private const SESSION_GUEST_VERSION_KEY = 'tuturin_guest_version';

    public function __construct(
        private readonly TuturInApiClient $apiClient,
    ) {
    }

    public function send(Request $request): JsonResponse
    {
        $validated = $request->validate([
            'message' => ['required', 'string', 'max:4000'],
            'conversation_id' => ['nullable', 'integer'],
            'new_conversation' => ['nullable', 'boolean'],
        ]);

        $question = trim($validated['message']);
        if ($question === '') {
            return response()->json([
                'success' => false,
                'message' => 'Pertanyaan tidak boleh kosong.',
            ], 422);
        }

        if (Auth::check()) {
            return $this->handleAuthenticatedTurn(
                $question,
                $validated['conversation_id'] ?? null,
            );
        }

        return $this->handleGuestTurn(
            $request,
            $question,
            (bool) ($validated['new_conversation'] ?? false),
        );
    }

    public function resetGuest(Request $request): JsonResponse
    {
        if (!Auth::check()) {
            $request->session()->put(self::SESSION_GUEST_CONVERSATION_KEY, (string) Str::uuid());
            $request->session()->put(self::SESSION_GUEST_VERSION_KEY, 0);
        }

        return response()->json(['success' => true]);
    }

    private function handleAuthenticatedTurn(string $question, ?int $conversationId): JsonResponse
    {
        $user = Auth::user();
        $ownerId = 'user-' . $user->id;
        $conversation = null;

        if ($conversationId !== null) {
            $conversation = $user->conversations()->findOrFail($conversationId);

            if (empty($conversation->external_conversation_id)) {
                $conversation->external_conversation_id = (string) Str::uuid();
                $conversation->backend_version = 0;
                $conversation->save();
            }

            $externalConversationId = $conversation->external_conversation_id;
            $expectedVersion = (int) $conversation->backend_version;
        } else {
            $externalConversationId = (string) Str::uuid();
            $expectedVersion = 0;
        }

        try {
            $reply = $this->apiClient->sendTurn(
                conversationId: $externalConversationId,
                ownerId: $ownerId,
                expectedVersion: $expectedVersion,
                question: $question,
            );
        } catch (TuturInApiException $e) {
            $resetRequired = $e->statusCode === 409 && $e->errorCode === 'VERSION_CONFLICT';

            return response()->json([
                'success' => false,
                'message' => $resetRequired
                    ? 'Sesi percakapan di server AI sudah kedaluwarsa atau tidak sinkron. Silakan mulai Percakapan Baru.'
                    : $e->getMessage(),
                'error_code' => $e->errorCode,
                'reset_required' => $resetRequired,
            ], $e->statusCode);
        }

        $result = $reply['result'];
        $answer = $this->extractAnswer($result);
        $newVersion = (int) $reply['version'];

        $savedConversation = DB::transaction(function () use (
            $conversation,
            $user,
            $question,
            $answer,
            $externalConversationId,
            $newVersion
        ): Conversation {
            if ($conversation === null) {
                $conversation = $user->conversations()->create([
                    'title' => mb_substr($question, 0, 50),
                    'external_conversation_id' => $externalConversationId,
                    'backend_version' => $newVersion,
                ]);
            } else {
                $conversation->backend_version = $newVersion;
                $conversation->save();
            }

            $conversation->messages()->create([
                'role' => 'user',
                'content' => $question,
            ]);

            $conversation->messages()->create([
                'role' => 'assistant',
                'content' => $answer,
            ]);

            return $conversation;
        });

        return $this->buildSuccessResponse($savedConversation->id, $answer, $result);
    }

    private function handleGuestTurn(Request $request, string $question, bool $newConversation): JsonResponse
    {
        $session = $request->session();

        $ownerId = $session->get(self::SESSION_GUEST_OWNER_KEY);
        if (!is_string($ownerId) || $ownerId === '') {
            $ownerId = 'guest-' . Str::uuid();
            $session->put(self::SESSION_GUEST_OWNER_KEY, $ownerId);
        }

        $externalConversationId = $session->get(self::SESSION_GUEST_CONVERSATION_KEY);
        $expectedVersion = (int) $session->get(self::SESSION_GUEST_VERSION_KEY, 0);

        if ($newConversation || !is_string($externalConversationId) || $externalConversationId === '') {
            $externalConversationId = (string) Str::uuid();
            $expectedVersion = 0;
            $session->put(self::SESSION_GUEST_CONVERSATION_KEY, $externalConversationId);
            $session->put(self::SESSION_GUEST_VERSION_KEY, 0);
        }

        try {
            $reply = $this->apiClient->sendTurn(
                conversationId: $externalConversationId,
                ownerId: $ownerId,
                expectedVersion: $expectedVersion,
                question: $question,
            );
        } catch (TuturInApiException $e) {
            if ($e->statusCode === 409 && $e->errorCode === 'VERSION_CONFLICT') {
                // Konteks tamu di Redis kedaluwarsa; mulai ulang konteks sesi tamu secara aman.
                $externalConversationId = (string) Str::uuid();
                $session->put(self::SESSION_GUEST_CONVERSATION_KEY, $externalConversationId);
                $session->put(self::SESSION_GUEST_VERSION_KEY, 0);

                return response()->json([
                    'success' => false,
                    'message' => 'Sesi percakapan sementara Anda telah kedaluwarsa. Silakan kirim ulang pertanyaan Anda.',
                    'error_code' => $e->errorCode,
                    'reset_required' => true,
                ], 409);
            }

            return response()->json([
                'success' => false,
                'message' => $e->getMessage(),
                'error_code' => $e->errorCode,
            ], $e->statusCode);
        }

        $session->put(self::SESSION_GUEST_VERSION_KEY, (int) $reply['version']);

        $result = $reply['result'];
        $answer = $this->extractAnswer($result);

        return $this->buildSuccessResponse(null, $answer, $result);
    }

    /**
     * @param array<string, mixed> $result
     */
    private function extractAnswer(array $result): string
    {
        $answer = trim((string) ($result['answer'] ?? $result['message'] ?? ''));

        return $answer !== ''
            ? $answer
            : 'Maaf, belum ada jawaban yang dapat ditampilkan.';
    }

    /**
     * @param array<string, mixed> $result
     */
    private function buildSuccessResponse(?int $conversationId, string $answer, array $result): JsonResponse
    {
        return response()->json([
            'success' => true,
            'conversation_id' => $conversationId,
            'answer' => $answer,
            'status' => $result['status'] ?? null,
            'inference_status' => $result['inference']['status'] ?? null,
            'clarification' => $this->normalizeClarification($result['clarification'] ?? null),
        ]);
    }

    /**
     * @return array<string, mixed>|null
     */
    private function normalizeClarification(mixed $clarification): ?array
    {
        if (!is_array($clarification)) {
            return null;
        }

        $options = [];
        if (isset($clarification['options']) && is_array($clarification['options'])) {
            foreach ($clarification['options'] as $opt) {
                if (!is_array($opt)) {
                    continue;
                }
                $options[] = [
                    'choice' => $opt['choice'] ?? null,
                    'name' => $opt['name'] ?? 'Tidak diketahui',
                    'gender' => $opt['gender'] ?? 'Tidak diketahui',
                    'marga' => $opt['marga'] ?? 'Tidak diketahui',
                    'generasi' => $opt['generasi'] ?? 'Tidak diketahui',
                ];
            }
        }

        return [
            'required' => (bool) ($clarification['required'] ?? false),
            'reason' => $clarification['reason'] ?? null,
            'role' => $clarification['role'] ?? null,
            'options' => $options,
            'cancel_supported' => (bool) ($clarification['cancel_supported'] ?? false),
            'cancelled' => (bool) ($clarification['cancelled'] ?? false),
        ];
    }
}
