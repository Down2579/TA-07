<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <meta name="theme-color" content="@yield('theme-color', '#510d1b')">
    <meta name="description" content="@yield('description', 'TuturIn - Platform Partuturan Batak Toba')">

    <title>@yield('title', 'TuturIn')</title>

    <link rel="icon" type="image/svg+xml" href="{{ asset('favicon.svg') }}?v=2">

    @stack('fonts')
    @stack('styles')
</head>
<body>
    @yield('content')

    @stack('scripts')
</body>
</html>
