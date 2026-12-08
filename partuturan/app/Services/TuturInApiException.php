<?php

namespace App\Services;

use RuntimeException;

class TuturInApiException extends RuntimeException
{
    public function __construct(
        string $message,
        public readonly int $statusCode = 500,
        public readonly ?string $errorCode = null,
        public readonly ?string $dependency = null,
    ) {
        parent::__construct($message, $statusCode);
    }
}
