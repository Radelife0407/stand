def build_response(success: bool, data = None, error: str = None) -> dict:
    response = {'success': success}
    if not success:
        response['error'] = error
    elif data:
        response['data'] = data
    return response