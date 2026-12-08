<?php

namespace App\Services;

use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Client\Response;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Str;

class TuturInApiClient
{
    private string $baseUrl;
    private string $serviceToken;
    private int $timeout;

    public function __construct(
        ?string $baseUrl = null,
        ?string $serviceToken = null,
        ?int $timeout = null,
    ) {
        $this->baseUrl = rtrim((string) ($baseUrl ?? config('services.tuturin.base_url', 'http://127.0.0.1:8000')), '/');
        $this->serviceToken = trim((string) ($serviceToken ?? config('services.tuturin.service_token', '')));
        $this->timeout = max(5, (int) ($timeout ?? config('services.tuturin.timeout', 180)));
    }

    /**
     * Kirim satu giliran percakapan ke backend FastAPI TuturIn.
     *
     * @return array<string, mixed>
     */
    public function sendTurn(
        string $conversationId,
        string $ownerId,
        int $expectedVersion,
        string $question,
        ?string $turnId = null,
    ): array {
        if ($this->baseUrl === '' || $this->serviceToken === '') {
            throw new TuturInApiException(
                'Konfigurasi layanan TuturIn belum lengkap di server.',
                503,
                'NOT_CONFIGURED'
            );
        }

        $turnId = $turnId ?: (string) Str::uuid();
        $url = "{$this->baseUrl}/v1/conversations/{$conversationId}/turns";
        $payload = [
            'conversation_id' => $conversationId,
            'turn_id' => $turnId,
            'expected_version' => $expectedVersion,
            'question' => $question,
        ];

        $maxAttempts = 3;

        for ($attempt = 1; $attempt <= $maxAttempts; $attempt++) {
            try {
                $response = Http::timeout($this->timeout)
                    ->connectTimeout(5)
                    ->acceptJson()
                    ->withToken($this->serviceToken)
                    ->withHeaders([
                        'X-TuturIn-User-ID' => $ownerId,
                    ])
                    ->post($url, $payload);
            } catch (ConnectionException $e) {
                if ($attempt < 2) {
                    usleep(400_000);
                    continue;
                }

                throw new TuturInApiException(
                    'Tidak dapat terhubung ke layanan AI TuturIn. Pastikan backend Python sedang berjalan.',
                    503,
                    'BACKEND_UNREACHABLE'
                );
            }

            if ($response->successful()) {
                $data = $response->json();

                if (!is_array($data) || !isset($data['result'], $data['version'])) {
                    throw new TuturInApiException(
                        'Respons backend TuturIn tidak sesuai format yang diharapkan.',
                        502,
                        'INVALID_RESPONSE'
                    );
                }

                return $data;
            }

            $detail = $this->extractDetail($response);
            $errorCode = $detail['code'] ?? null;
            $dependency = $detail['dependency'] ?? null;

            $shouldRetry = $response->status() === 503
                || ($response->status() === 409 && $errorCode === 'TURN_IN_PROGRESS');

            if ($shouldRetry && $attempt < $maxAttempts) {
                usleep(500_000 * $attempt);
                continue;
            }

            throw $this->mapErrorResponse($response->status(), $errorCode, $dependency);
        }

        throw new TuturInApiException(
            'Layanan TuturIn sedang sibuk. Silakan coba lagi beberapa saat.',
            503,
            'RETRY_EXHAUSTED'
        );
    }

    /**
     * @return array<string, mixed>
     */
    private function extractDetail(Response $response): array
    {
        $json = $response->json();
        if (!is_array($json)) {
            return [];
        }

        $detail = $json['detail'] ?? [];
        return is_array($detail) ? $detail : [];
    }

    private function mapErrorResponse(int $status, ?string $code, ?string $dependency): TuturInApiException
    {
        return match (true) {
            $status === 401 => new TuturInApiException(
                'Autentikasi internal ke layanan TuturIn gagal. Periksa TUTURIN_SERVICE_TOKEN.',
                502,
                $code ?? 'UNAUTHORIZED'
            ),
            $status === 409 && $code === 'TURN_IN_PROGRESS' => new TuturInApiException(
                'Pertanyaan sebelumnya masih diproses. Tunggu sebentar lalu coba lagi.',
                409,
                $code
            ),
            $status === 409 => new TuturInApiException(
                'Sesi percakapan tidak sinkron dengan backend.',
                409,
                $code ?? 'VERSION_CONFLICT'
            ),
            $status === 422 => new TuturInApiException(
                'Permintaan tidak valid untuk diproses oleh layanan TuturIn.',
                422,
                $code ?? 'INVALID_REQUEST'
            ),
            $status === 503 => new TuturInApiException(
                $dependency
                    ? "Layanan pendukung ({$dependency}) belum siap. Pastikan Neo4j, Ollama, dan Redis aktif."
                    : 'Layanan AI TuturIn belum siap.',
                503,
                $code ?? 'NOT_READY',
                $dependency
            ),
            default => new TuturInApiException(
                'Terjadi gangguan pada layanan AI TuturIn saat memproses pertanyaan.',
                500,
                $code ?? 'INTERNAL_ERROR'
            ),
        };
    }
}
