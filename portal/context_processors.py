from .models import PortalSetting


def portal_branding(request):
    settings = PortalSetting.objects.first()
    return {"portal_settings": settings}
