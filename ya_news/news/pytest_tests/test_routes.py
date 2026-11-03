from http import HTTPStatus

import pytest

from .constants import HOME_URL, LOGIN_URL, LOGOUT_URL, SIGNUP_URL


@pytest.mark.parametrize(
    'url',
    (
        HOME_URL,
        LOGIN_URL,
        SIGNUP_URL,
    ),
)
def test_public_pages_available_to_anonymous(
        client,
        url,
        db,
):
    """Публичные страницы доступны анонимному пользователю."""
    response = client.get(url)

    assert response.status_code == HTTPStatus.OK


def test_news_detail_page_available_to_anonymous(
        detail_url,
        client,
        db,
):
    """Страница новости доступна анонимному пользователю."""
    response = client.get(detail_url)

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    'url_fixture',
    (
        'edit_url',
        'delete_url',
    ),
)
def test_private_pages_available_to_author(
        url_fixture,
        author_client,
        request,
        db,
):
    """Страницы редактирования и удаления доступны автору."""
    url = request.getfixturevalue(url_fixture)

    response = author_client.get(url)

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    'url_fixture',
    (
        'delete_url',
        'edit_url',
    ),
)
def test_private_pages_unavailable_to_reader(
        url_fixture,
        reader_client,
        request,
        db,
):
    """Страницы редактирования и удаления недоступны читателю."""
    url = request.getfixturevalue(url_fixture)

    response = reader_client.get(url)

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize(
    'url_fixture',
    (
        'delete_url',
        'edit_url',
    ),
)
def test_anonymous_redirected_to_login(
        url_fixture,
        client,
        request,
        db,
):
    """Редирект анонимного пользователя на страницу авторизации."""
    url = request.getfixturevalue(url_fixture)
    expected_url = f'{LOGIN_URL}?next={url}'

    response = client.get(url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


def test_logout_accepts_post_request(
        author_client,
        db,
):
    """Выход реализуется через POST."""
    response = author_client.post(LOGOUT_URL)

    assert response.status_code == HTTPStatus.OK
    assert '_auth_user_id' not in author_client.session


def test_logout_rejects_get_request(
        author_client,
        db,
):
    """Выход через GET невозможен."""
    response = author_client.get(LOGOUT_URL)

    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
