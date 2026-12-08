
<?php

use Illuminate\Support\Facades\Route;
use App\Http\Controllers\AuthController;
use App\Http\Controllers\ChatbotController;
use App\Http\Controllers\ChatHistoryController;

// Landing Page - bisa diakses semua orang
Route::view('/', 'pages.home')->name('home');

// Halaman Login dan Registrasi
Route::view('/login', 'pages.login')
    ->middleware('guest')
    ->name('login');

// Proses Login
Route::post('/login', [AuthController::class, 'login'])
    ->middleware('guest')
    ->name('login.process');

// Proses Registrasi
Route::post('/register', [AuthController::class, 'register'])
    ->middleware('guest')
    ->name('register');

// Halaman Chatbot - bisa diakses tanpa login
Route::view('/chatbot', 'pages.chatbot')
    ->name('chatbot');

// Pengiriman pertanyaan ke backend AI TuturIn (tamu dan pengguna login)
Route::post('/chat/send', [ChatbotController::class, 'send'])
    ->middleware('throttle:tuturin-chat')
    ->name('chat.send');

// Reset konteks sesi tamu saat memulai percakapan baru
Route::post('/chat/reset', [ChatbotController::class, 'resetGuest'])
    ->name('chat.reset');

// Riwayat percakapan - hanya untuk pengguna yang sudah login
Route::middleware('auth')->group(function () {
    Route::get('/chat/history', [ChatHistoryController::class, 'index'])
        ->name('chat.history.index');
});

// Proses Logout - hanya pengguna yang sudah login
Route::post('/logout', [AuthController::class, 'logout'])
    ->middleware('auth')
    ->name('logout');
