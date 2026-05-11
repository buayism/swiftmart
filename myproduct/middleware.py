from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from django.contrib.auth.models import AnonymousUser as DjangoAnonymousUser
from myproduct.mongo_models import User
from mongoengine import DoesNotExist

class MongoUserMiddleware(MiddlewareMixin):
    def process_request(self, request):
        user_id = request.session.get('user_id')
        
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                user.last_activity = timezone.now()
                user.save()
                
                # Set the MongoDB user
                request.mongo_user = user
                
                # Also set as request.user for compatibility
                # But mark it so Django auth doesn't try to query it
                request.user = user
                request._cached_user = user  # Prevent Django auth from overriding
                
            except (DoesNotExist, Exception) as e:
                request.mongo_user = None
                if 'user_id' in request.session:
                    del request.session['user_id']
        else:
            request.mongo_user = None