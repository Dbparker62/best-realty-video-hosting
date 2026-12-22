"""Turn browser-captured lead attribution into a short human-readable label."""


def lead_source_label(attribution: dict | None) -> str:
    """
    Examples:
      {"utm_source": "instagram", "utm_medium": "bio"}       -> "instagram / bio"
      {"utm_source": "youtube", "utm_campaign": "nj-license"} -> "youtube (campaign: nj-license)"
      {"inferred_source": "instagram-app"}                    -> "instagram-app (no UTM tag)"
      None / {}                                               -> "Direct / unknown"
    """
    a = attribution or {}
    source = (a.get("utm_source") or "").strip()
    medium = (a.get("utm_medium") or "").strip()
    campaign = (a.get("utm_campaign") or "").strip()

    if source or medium:
        label = " / ".join(part for part in (source, medium) if part)
        if campaign:
            label += f" (campaign: {campaign})"
        return label

    inferred = (a.get("inferred_source") or "").strip()
    if inferred:
        return f"{inferred} (no UTM tag)"

    return "Direct / unknown"


# First match wins, checked against the UTM source, then the referrer guess.
_CHANNELS = (
    ("YouTube", ("youtube", "youtu.be", "yt")),
    ("LinkedIn", ("linkedin", "lnkd")),
    ("Meta", ("facebook", "instagram", "meta", "fb", "ig")),
    ("Google", ("google", "adwords", "gads")),
)


def lead_channel(attribution: dict | None) -> str:
    """Google, Meta, YouTube or LinkedIn; otherwise "Other", or "Direct / unknown"."""
    a = attribution or {}
    source = ((a.get("utm_source") or "").strip() or (a.get("inferred_source") or "").strip()).lower()
    if not source:
        return "Direct / unknown"
    for channel, names in _CHANNELS:
        # Short names must match the whole source ("ig" shouldn't match "digital").
        if any(source == n or (len(n) > 4 and n in source) for n in names):
            return channel
    return "Other"
