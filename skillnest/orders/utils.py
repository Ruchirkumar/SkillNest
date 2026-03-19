def user_can_access_order(user, order):
    return user.is_authenticated and user.id in {order.client_id, order.freelancer_id}
