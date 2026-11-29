import { NextResponse, type NextRequest } from 'next/server';

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const hasToken = Boolean(request.cookies.get('admin_token')?.value.trim());
  const isLogin = pathname === '/admin/login' || pathname === '/admin/login/';

  if (!hasToken && !isLogin) {
    return NextResponse.redirect(new URL('/admin/login', request.url));
  }
  if (hasToken && isLogin) {
    return NextResponse.redirect(new URL('/admin', request.url));
  }
  return NextResponse.next();
}

export const config = {
  matcher: ['/admin', '/admin/:path*'],
};
