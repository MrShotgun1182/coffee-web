SITE_NAME_EN = "Coffee House"
SITE_NAME_FA = "کافی هاوس"


def site_branding(request):
    return {"site_name_en": SITE_NAME_EN, "site_name_fa": SITE_NAME_FA}
