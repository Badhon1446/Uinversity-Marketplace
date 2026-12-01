from .models import Cart, Profile


def get_total_items(request):
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user)
            return {'cart_items_count': cart.get_total_items()}
        except Cart.DoesNotExist:
            return {'cart_items_count': 0}
    return {'cart_items_count': 0}


def user_avatar(request):
    """Resolve the navbar/profile avatar URL from uploaded Profile image or Google SocialAccount."""
    if not request.user.is_authenticated:
        return {'user_avatar_url': None}

    profile = Profile.objects.filter(user=request.user).first()
    if profile and profile.image:
        return {'user_avatar_url': profile.image.url}

    social_account = request.user.socialaccount_set.first()
    if social_account:
        avatar_url = social_account.extra_data.get('picture')
        if not avatar_url:
            try:
                avatar_url = social_account.get_avatar_url()
            except Exception:
                avatar_url = None
        if avatar_url:
            return {'user_avatar_url': avatar_url}

    return {'user_avatar_url': None}