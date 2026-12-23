from django.utils import timezone

from catalog.templatetags.catalog_display import PERSIAN_DIGITS, toman_price
from .member_details import member_details
from .models import Enrollment
from .settlement import award_history
from .standings import standings

MONTHS = "فروردین اردیبهشت خرداد تیر مرداد شهریور مهر آبان آذر دی بهمن اسفند".split()
ORDINALS = {1: "اول", 2: "دوم", 3: "سوم"}
BADGES = {
    "podium": ("روی سکو", "رتبه {} لیگ", None),
    "top_ten": ("ده کافه برتر", "حضور در جمع ده کافه اول", "۱۰"),
    "four_weeks": ("چهار هفته پیاپی", "خرید در چهار هفته متوالی", "۴"),
    "five_referrals": ("پنج دعوت موفق", "دعوت از پنج کافه تأییدشده", "۵"),
}


def period(season):
    return f"{MONTHS[season.month - 1]} {str(season.year).translate(PERSIAN_DIGITS)}"


def league_context(customer, query):
    now = timezone.now()
    entries = list(Enrollment.objects.filter(
        profile__user=customer, approved_at__isnull=False, season__published_at__lte=now,
        season__starts_at__lte=now,
    ).select_related("season", "season__settlement", "profile").order_by("-season__starts_at"))
    if not entries:
        return {"league": True, **member_details(customer)}
    selected = next((e for e in entries if str(e.season_id) == query.get("season")), entries[0])
    season = selected.season
    final = getattr(getattr(season, "settlement", None), "finalized_at", None)
    board = standings(customer, season)
    rows = board.get("rows", [])
    rank = board.get("rank")
    for row in rows:
        delta = row.get("movement")
        row["change"] = "—" if not delta else f"{toman_price(abs(delta))} {'↑' if delta > 0 else '↓'}"
    history = query.get("history") == "1"
    expanded = query.get("all") == "1"
    badges = []
    count = 0
    prize = 0
    awards = award_history(customer).select_related("enrollment__season__settlement")
    for award in awards:
        current = award.enrollment_id == selected.pk
        if award.kind == "prize":
            if current:
                prize = award.amount_toman
            continue
        if current:
            count += 1
        if not current and not history:
            continue
        source = award.enrollment.season
        title, description, number = BADGES[award.kind]
        if award.kind == "podium":
            place = source.settlement.results[str(award.enrollment_id)]["rank"]
            description = description.format(ORDINALS[place])
            number = toman_price(place)
        badges.append(dict(kind=award.kind, title=title, description=description,
                           number=number, period=period(source)))
    has_awards = bool(badges) or awards.exclude(kind="prize").exists()
    if not history:
        badges.sort(key=lambda badge: list(BADGES).index(badge["kind"]))
    return {
        **member_details(customer, selected, board["progress"]),
        "league": True, "seasons": [(e.season_id, period(e.season)) for e in entries],
        "season": season, "period": period(season), "final": final, "active": now < season.ends_at,
        "name": selected.profile.name or str(selected), "points": board["progress"]["points"],
        "rank": rank, "place": ORDINALS.get(rank) or (toman_price(rank) if rank else ""),
        "rows": rows if expanded else rows[:3], "total": len(rows), "expanded": expanded,
        "history": history, "has_awards": has_awards, "badges": badges, "count": count, "prize": prize,
        "gap": board.get("gap"), "days": board["remaining"].days,
    }
