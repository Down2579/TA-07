<?php

namespace App\Http\Controllers;

use App\Models\User;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Validation\ValidationException;

class AuthController extends Controller
{
    // Proses pendaftaran akun
    public function register(Request $request)
    {
        $validated = $request->validate([
            'name' => ['required', 'string', 'max:255'],
            'email' => ['required', 'email', 'max:255', 'unique:users,email'],
            'password' => ['required', 'string', 'min:8', 'confirmed'],
        ]);

        User::create([
            'name' => $validated['name'],
            'email' => $validated['email'],
            'password' => $validated['password'],
        ]);

        // Setelah registrasi, arahkan pengguna ke halaman login.
        return redirect()->route('login')
            ->with('success', 'Registrasi berhasil! Silakan masuk menggunakan akun Anda.');
    }

    // Proses login
public function login(Request $request)
{
    $credentials = $request->validate([
        'email' => ['required', 'email'],
        'password' => ['required', 'string'],
    ]);

    if (!Auth::attempt(
        $credentials,
        $request->boolean('remember')
    )) {
        throw ValidationException::withMessages([
            'email' => 'Email atau kata sandi tidak sesuai.',
        ]);
    }

    // Perbarui session setelah berhasil login.
    $request->session()->regenerate();

    // Tandai bahwa pengguna baru saja login.
    $request->session()->flash('start_new_chat', true);

    return redirect()->intended(route('chatbot'));
}

    // Proses logout
    public function logout(Request $request)
    {
        Auth::logout();

        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect()->route('chatbot')
        ->with('success', 'Anda berhasil keluar.');
    }
}
