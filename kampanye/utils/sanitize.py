from django.utils.html import strip_tags

def sanitize_and_warn(field_name, original_text):
    return strip_tags(original_text).strip()
