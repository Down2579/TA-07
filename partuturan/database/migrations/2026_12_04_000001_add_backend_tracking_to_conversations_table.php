<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('conversations', function (Blueprint $table) {
            $table->string('external_conversation_id', 64)
                ->nullable()
                ->unique()
                ->after('user_id');

            $table->unsignedInteger('backend_version')
                ->default(0)
                ->after('title');
        });
    }

    public function down(): void
    {
        Schema::table('conversations', function (Blueprint $table) {
            $table->dropUnique(['external_conversation_id']);
            $table->dropColumn([
                'external_conversation_id',
                'backend_version',
            ]);
        });
    }
};
