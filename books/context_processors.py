def wishlist_count(request):
    """
    Make the user's wishlist count available in all templates as `wishlist_count`.
    """
    if request.user.is_authenticated:
        from books.models import Wishlist
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        return {'wishlist_count': wishlist.books.count()}
    return {'wishlist_count': 0}
