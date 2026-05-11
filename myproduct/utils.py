from django.http import Http404

def mongo_get_or_404(model_class, **kwargs):
    """
    MongoEngine equivalent of Django's get_object_or_404
    """
    try:
        return model_class.objects.get(**kwargs)
    except model_class.DoesNotExist:
        raise Http404(f"{model_class.__name__} matching query does not exist.")
    except Exception as e:
        raise Http404(f"Error retrieving {model_class.__name__}: {str(e)}")