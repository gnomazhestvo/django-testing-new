from http import HTTPStatus

import pytest
from news.models import Comment

from .constants import BAD_WORDS, WARNING

FORM_DATA = {
    'text': 'Тестовый комментарий'
}


def test_anonymous_cannot_create_comment(
        detail_url,
        client,
        db,
):
    """Анонимный пользователь не может писать комментарии."""
    comments_before = set(Comment.objects.values_list('pk', flat=True))

    response = client.post(detail_url, data=FORM_DATA)

    comments_after = set(Comment.objects.values_list('pk', flat=True))
    assert response.status_code == HTTPStatus.FOUND
    assert comments_after == comments_before


def test_author_can_create_comment(
        detail_url,
        author,
        author_client,
        news,
        db,
):
    """Автор может писать комментарии."""
    comments_before = set(Comment.objects.values_list('pk', flat=True))

    response = author_client.post(detail_url, data=FORM_DATA)

    new_comments = Comment.objects.exclude(pk__in=comments_before)
    new_comment = new_comments.get()
    assert response.status_code == HTTPStatus.FOUND
    assert new_comments.count() == 1
    assert new_comment.text == FORM_DATA['text']
    assert new_comment.author == author
    assert new_comment.news == news


@pytest.mark.parametrize(
    'url_fixture',
    (
        'detail_url',
        'delete_url',
        'edit_url',
    ),
)
def test_success_redirect_to_comment_anchor(
        url_fixture,
        detail_url,
        author_client,
        request,
        db,
):
    """Редирект комментатора на страницу новости с якорем #comments."""
    url = request.getfixturevalue(url_fixture)
    expected_url = f'{detail_url}#comments'

    response = author_client.post(url, data=FORM_DATA)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


@pytest.mark.parametrize(
    'bad_word',
    BAD_WORDS,
)
@pytest.mark.parametrize(
    'url_fixture',
    (
        'detail_url',
        'edit_url',
    ),
)
def test_bad_words_rejected(
        comment,
        author_client,
        url_fixture,
        bad_word,
        request,
        db,
):
    """Комментарий со стоп-словом не сохраняется при создании и изменении."""
    url = request.getfixturevalue(url_fixture)
    form_data = FORM_DATA | {'text': f'Текст, {bad_word}, текст.'}
    comments_count = Comment.objects.count()
    old_text = comment.text

    response = author_client.post(url, data=form_data)

    form = response.context['form']
    comment.refresh_from_db()
    assert WARNING in form.errors['text']
    assert Comment.objects.count() == comments_count
    assert comment.text == old_text


def test_author_can_edit_text_without_changing_author_and_news(
        author,
        author_client,
        edit_url,
        news,
        comment,
        db,
):
    """Автор может изменить текст комментария, но не новость и автора."""
    form_data = FORM_DATA | {
        'text': 'Новый текст',
        'author': 'another',
        'news': 'another',
    }

    response = author_client.post(edit_url, data=form_data)

    saved_comment = Comment.objects.get(pk=comment.pk)
    assert response.status_code == HTTPStatus.FOUND
    assert saved_comment.text == form_data['text']
    assert saved_comment.author == author
    assert saved_comment.news == news


def test_author_can_delete_its_comment(
        author_client,
        comment,
        delete_url,
        db,
):
    """Автор может удалить свой комментарий."""
    response = author_client.post(delete_url)

    assert response.status_code == HTTPStatus.FOUND
    assert not Comment.objects.filter(pk=comment.pk).exists()


@pytest.mark.parametrize(
    'url_fixture',
    (
        'edit_url',
        'delete_url',
    ),
)
def test_reader_cannot_edit_or_delete_comment(
        reader_client,
        comment,
        url_fixture,
        request,
        db,
):
    """Читатель не может редактировать и удалять комментарии."""
    url = request.getfixturevalue(url_fixture)
    old_text = comment.text

    response = reader_client.post(url, data=FORM_DATA)

    saved_comment = Comment.objects.filter(pk=comment.pk).first()
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert saved_comment is not None
    assert saved_comment.text == old_text
