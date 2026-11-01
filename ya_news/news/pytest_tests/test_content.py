from django.urls import reverse

from news.forms import CommentForm

from .constants import NEWS_ON_PAGE


def test_news_count_on_page_is_limited(
        news_bulk,
        reader_client,
        db,
):
    url = reverse('news:home')

    response = reader_client.get(url)
    object_list = list(response.context['object_list'])

    assert len(object_list) == NEWS_ON_PAGE


def test_news_sorted_newest_first(
        news_bulk,
        reader_client,
        db,
):
    url = reverse('news:home')

    response = reader_client.get(url)
    object_list = list(response.context['object_list'])
    news_dates = [news.date for news in object_list]

    assert news_dates == sorted(news_dates, reverse=True)


def test_comments_sorted_oldest_first(
        comments,
        news,
        reader_client,
        db,
):
    url = reverse('news:detail', args=(news.pk,))

    response = reader_client.get(url)
    news_comments = response.context['news'].comment_set.all()
    comments_dates = [comment.created for comment in news_comments]

    assert len(comments_dates) > 1
    assert comments_dates == sorted(comments_dates)


def test_anonymous_cannot_get_comment_form(
        client,
        news,
        db,
):
    url = reverse('news:detail', args=(news.pk,))

    response = client.get(url)

    assert 'form' not in response.context


def test_author_has_comment_form(
        author_client,
        news,
        db,
):
    url = reverse('news:detail', args=(news.pk,))

    response = author_client.get(url)

    assert 'form' in response.context
    assert isinstance(response.context['form'], CommentForm)
