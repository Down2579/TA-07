<?php

namespace App\Providers;

use Illuminate\Cache\RateLimiting\Limit;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\RateLimiter;
use Illuminate\Support\ServiceProvider;

class AppServiceProvider extends ServiceProvider
{
    /**
     * Register any application services.
     */
    public function register(): void
    {
        //
    }

    /**
     * Bootstrap any application services.
     */
    public function boot(): void
    {
        RateLimiter::for('tuturin-chat', function (Request $request) {
            if ($request->user()) {
                return Limit::perMinute(30)->by('user:' . $request->user()->id);
            }

            return [
                Limit::perMinute(10)->by('guest-ip:' . $request->ip()),
                Limit::perHour(60)->by('guest-hour-ip:' . $request->ip()),
            ];
        });
    }
}
