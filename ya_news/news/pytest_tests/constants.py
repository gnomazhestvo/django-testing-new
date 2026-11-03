from django.urls import reverse

NEWS_ON_PAGE = 10
BAD_WORDS = (
    'редиска',
    'негодяй',
)
WARNING = 'Не ругайтесь!'

HOME_URL = reverse('news:home')
LOGIN_URL = reverse('users:login')
LOGOUT_URL = reverse('users:logout')
SIGNUP_URL = reverse('users:signup')
