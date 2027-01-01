from django.conf import settings
from django.http import JsonResponse


class RejectCrossSiteMiddleware:
    """拒绝其他网站从用户浏览器里发来的请求（CORS 只挡读取响应，挡不住请求执行）。

    这不是登录校验：没有 Origin / Sec-Fetch-Site 头的非浏览器请求不受影响。
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith(settings.MEDIA_URL):
            origin = request.headers.get('Origin')
            if origin:
                allowed = (origin in settings.CORS_ALLOWED_ORIGINS
                           or origin == f'{request.scheme}://{request.get_host()}')
            else:
                allowed = request.headers.get('Sec-Fetch-Site') != 'cross-site'
            if not allowed:
                return JsonResponse({'error': '不允许的请求来源'}, status=403)
        return self.get_response(request)
