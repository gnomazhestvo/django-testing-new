from datetime import timedelta

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from news.models import Comment, News

from .constants import NEWS_ON_PAGE


@pytest.fixture
def author(django_user_model, db):
    return django_user_model.objects.create(username='Автор')


@pytest.fixture
def reader(django_user_model, db):
    return django_user_model.objects.create(username='Читатель')


@pytest.fixture
def author_client(author, db):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def reader_client(reader, db):
    client = Client()
    client.force_login(reader)
    return client


@pytest.fixture
def news(db):
    return News.objects.create(
        title='Одна тестовая новость',
        text='Текст одной тестовой новости',
    )


@pytest.fixture
def comment(author, news, db):
    return Comment.objects.create(
        news=news,
        author=author,
        text='Тестовый комментарий',
    )


@pytest.fixture
def news_bulk(db):
    today = timezone.now().date()
    return News.objects.bulk_create(
        [
            News(
                title=f'Тестовая новость {index}',
                text=f'Текст тестовой новости {index}',
                date=today - timedelta(days=NEWS_ON_PAGE - index)
            )
            for index in range(NEWS_ON_PAGE + 1)
        ]
    )


@pytest.fixture
def comments(author, news, db):
    created_comments = Comment.objects.bulk_create(
        [
            Comment(
                news=news,
                author=author,
                text=f'Текст комментария {index}',
            )
            for index in range(NEWS_ON_PAGE + 1)
        ]
    )
    now = timezone.now()
    for index, comment in enumerate(created_comments):
        comment.created = now - timedelta(minutes=index)

    Comment.objects.bulk_update(created_comments, ['created'])
    return created_comments


@pytest.fixture
def detail_url(news):
    return reverse('news:detail', args=(news.pk,))


@pytest.fixture
def edit_url(comment):
    return reverse('news:edit', args=(comment.pk,))


@pytest.fixture
def delete_url(comment):
    return reverse('news:delete', args=(comment.pk,))
