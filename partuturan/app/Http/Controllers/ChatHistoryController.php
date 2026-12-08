<?php

namespace App\Http\Controllers;

use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Auth;

class ChatHistoryController extends Controller
{
    // Mengambil riwayat percakapan beserta seluruh pesannya.
    public function index(): JsonResponse
    {
        $conversations = Auth::user()
            ->conversations()
            ->select(['id', 'user_id', 'title', 'created_at', 'updated_at'])
            ->with([
                'messages' => function ($query) {
                    $query->select(['id', 'conversation_id', 'role', 'content', 'created_at'])
                        ->orderBy('id', 'asc');
                },
            ])
            ->orderByDesc('updated_at')
            ->get();

        return response()->json([
            'success' => true,
            'conversations' => $conversations,
        ]);
    }
}
