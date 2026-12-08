<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Conversation extends Model
{
    protected $fillable = [
        'user_id',
        'title',
        'external_conversation_id',
        'backend_version',
    ];

    /**
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'backend_version' => 'integer',
        ];
    }

    /**
     * Relasi: percakapan dimiliki oleh satu pengguna.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    /**
     * Relasi: satu percakapan memiliki banyak pesan.
     */
    public function messages(): HasMany
    {
        return $this->hasMany(Message::class);
    }
}
