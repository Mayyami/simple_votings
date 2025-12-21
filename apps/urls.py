from comment_app.views import index_page, comment_page, logout_view
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index_page),
    path('comment/', comment_page),
    path('login/', auth_views.LoginView.as_view()),
    path('logout/', logout_view)
]
