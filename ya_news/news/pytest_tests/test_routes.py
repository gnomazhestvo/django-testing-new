from http import HTTPStatus

import pytest
from django.urls import reverse

COMMENT_PRIVATE_PAGES = ('news:edit', 'news:delete')


@pytest.mark.django_db
@pytest.mark.parametrize(
    'name',
    (
        'news:home',
        'users:login',
        'users:signup',
    )
)
def test_public_pages_available_to_anonymous(
        client,
        name,
        db,
):
    url = reverse(name)

    response = client.get(url)

    assert response.status_code == HTTPStatus.OK


def test_news_detail_page_available_to_anonymous(
        client,
        news,
        db,
):
    url = reverse('news:detail', args=(news.pk,))

    response = client.get(url)

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    'name',
    (COMMENT_PRIVATE_PAGES)
)
def test_private_pages_available_to_author(
        author_client,
        comment,
        name,
        db,
):
    url = reverse(name, args=(comment.pk,))

    response = author_client.get(url)

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    'name',
    (COMMENT_PRIVATE_PAGES)
)
def test_private_pages_unavailable_to_reader(
        reader_client,
        comment,
        name,
        db,
):
    url = reverse(name, args=(comment.pk,))

    response = reader_client.get(url)

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize(
    'name',
    (COMMENT_PRIVATE_PAGES)
)
def test_anonymous_redirected_to_login(
        client,
        comment,
        name,
        db,
):
    url = reverse(name, args=(comment.pk,))
    login_url = reverse('users:login')
    expected_url = f'{login_url}?next={url}'

    response = client.get(url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


def test_logout_accepts_post_request(
        author_client,
        db,
):
    url = reverse('users:logout')
    assert '_auth_user_id' in author_client.session

    response = author_client.post(url)

    assert response.status_code == HTTPStatus.OK
    assert '_auth_user_id' not in author_client.session


def test_logout_rejects_get_request(
        author_client,
        db,
):
    url = reverse('users:logout')

    response = author_client.get(url)

    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
