from http import HTTPStatus

import pytest
from django.urls import reverse

from news.models import Comment

from . import constants

FORM_DATA = {
    'text': 'Тестовый комментарий'
}


def test_anonymous_cannot_create_comment(
        client,
        news,
        db,
):
    url = reverse('news:detail', args=(news.pk,))
    comments_before = set(Comment.objects.values_list('pk', flat=True))

    response = client.post(url, data=FORM_DATA)

    comments_after = set(Comment.objects.values_list('pk', flat=True))
    assert response.status_code == HTTPStatus.FOUND
    assert comments_after == comments_before


def test_author_can_create_comment(
        author,
        author_client,
        news,
        db,
):
    url = reverse('news:detail', args=(news.pk,))
    comments_before = set(Comment.objects.values_list('pk', flat=True))

    response = author_client.post(url, data=FORM_DATA)

    new_comments = Comment.objects.exclude(pk__in=comments_before)
    assert response.status_code == HTTPStatus.FOUND
    assert new_comments.count() == 1
    new_comment = new_comments.get()
    assert new_comment.text == FORM_DATA['text']
    assert new_comment.author == author
    assert new_comment.news == news


@pytest.mark.parametrize(
    ('name', 'obj_fixture'),
    (
        ('news:detail', 'news'),
        ('news:delete', 'comment'),
        ('news:edit', 'comment'),
    )
)
def test_success_redirect_to_comment_anchor(
        name,
        obj_fixture,
        author_client,
        news,
        comment,
        request,
        db,
):
    obj = request.getfixturevalue(obj_fixture)
    url = reverse(name, args=(obj.pk,))
    detail_url = reverse('news:detail', args=(news.pk,))
    expected_url = f'{detail_url}#comments'

    response = author_client.post(url, data=FORM_DATA)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


@pytest.mark.parametrize(
    'bad_word',
    constants.BAD_WORDS,
)
@pytest.mark.parametrize(
    ('name', 'obj_fixture'),
    (
        ('news:detail', 'news'),
        ('news:edit', 'comment'),
    )
)
def test_bad_words_rejected(
        name,
        comment,
        author_client,
        obj_fixture,
        bad_word,
        request,
        db,
):
    obj = request.getfixturevalue(obj_fixture)
    url = reverse(name, args=(obj.pk,))
    form_data = FORM_DATA | {'text': f'Текст, {bad_word}, текст.'}
    comments_count = Comment.objects.count()
    old_text = comment.text

    response = author_client.post(url, data=form_data)

    form = response.context['form']
    assert constants.WARNING in form.errors['text']
    assert Comment.objects.count() == comments_count
    comment.refresh_from_db()
    assert comment.text == old_text


def test_author_can_edit_text_without_changing_author_and_news(
        author,
        author_client,
        news,
        comment,
        db,
):
    url = reverse('news:edit', args=(comment.pk,))
    form_data = FORM_DATA | {
        'text': 'Новый текст', 'author': 'another', 'news': 'another'
    }

    response = author_client.post(url, data=form_data)

    assert response.status_code == HTTPStatus.FOUND
    saved_comment = Comment.objects.get(pk=comment.pk)
    assert saved_comment.text == form_data['text']
    assert saved_comment.author == author
    assert saved_comment.news == news


def test_author_can_delete_its_comment(
        author_client,
        comment,
        db,
):
    url = reverse('news:delete', args=(comment.pk,))

    response = author_client.post(url)

    assert response.status_code == HTTPStatus.FOUND
    assert not Comment.objects.filter(pk=comment.pk).exists()


@pytest.mark.parametrize(
    'name',
    (
        'news:edit',
        'news:delete',
    )
)
def test_reader_cannot_edit_or_delete_comment(
        name,
        reader_client,
        comment,
        db,
):
    url = reverse(name, args=(comment.pk,))
    old_text = comment.text

    response = reader_client.post(url, data=FORM_DATA)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.filter(pk=comment.pk).exists()
    comment.refresh_from_db()
    assert comment.text == old_text
