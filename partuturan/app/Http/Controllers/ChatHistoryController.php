<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;

class ChatHistoryController extends Controller
{
    // Menyimpan pesan dan balasan chatbot.
    public function store(Request $request)
    {
        $validated = $request->validate([
            'conversation_id' => ['nullable', 'integer'],
            'message' => ['required', 'string'],
            'reply' => ['required', 'string'],
        ]);

        // Mengambil percakapan milik pengguna.
        if (!empty($validated['conversation_id'])) {
            $conversation = Auth::user()
                ->conversations()
                ->findOrFail($validated['conversation_id']);
        } else {
            // Membuat percakapan baru.
            $conversation = Auth::user()->conversations()->create([
                'title' => mb_substr($validated['message'], 0, 50),
            ]);
        }

        // Menyimpan pesan pengguna.
        $conversation->messages()->create([
            'role' => 'user',
            'content' => $validated['message'],
        ]);

        // Menyimpan balasan chatbot.
        $conversation->messages()->create([
            'role' => 'assistant',
            'content' => $validated['reply'],
        ]);

        return response()->json([
            'success' => true,
            'conversation_id' => $conversation->id,
        ]);
    }

    // Mengambil riwayat percakapan beserta seluruh pesannya.
    public function index()
    {
        $conversations = Auth::user()
            ->conversations()
            ->with([
                'messages' => function ($query) {
                    $query->orderBy('id', 'asc');
                }
            ])
            ->latest()
            ->get();

        return response()->json([
            'success' => true,
            'conversations' => $conversations,
        ]);
    }
}
