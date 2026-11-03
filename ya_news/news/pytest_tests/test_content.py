from news.forms import CommentForm

from .constants import HOME_URL, NEWS_ON_PAGE


def test_news_count_on_page_is_limited(
        news_bulk,
        reader_client,
        db,
):
    """Число новостей ограничено настройками пагинации."""
    response = reader_client.get(HOME_URL)

    object_list = list(response.context['object_list'])
    assert len(object_list) == NEWS_ON_PAGE


def test_news_sorted_newest_first(
        news_bulk,
        reader_client,
        db,
):
    """Новости на главной отсортированы от новых к старым."""
    response = reader_client.get(HOME_URL)

    news_dates = [news.date for news in response.context['object_list']]
    assert news_dates == sorted(news_dates, reverse=True)


def test_comments_sorted_oldest_first(
        comments,
        detail_url,
        reader_client,
        db,
):
    """Комментарии к новости отсортированы от старых к новым."""
    response = reader_client.get(detail_url)

    news_comments = response.context['news'].comment_set.all()
    comments_dates = [comment.created for comment in news_comments]
    assert len(comments_dates) > 1
    assert comments_dates == sorted(comments_dates)


def test_anonymous_cannot_get_comment_form(
        client,
        detail_url,
        db,
):
    """Анонимному пользователю недоступна форма комментария."""
    response = client.get(detail_url)

    assert 'form' not in response.context


def test_author_has_comment_form(
        author_client,
        detail_url,
        db,
):
    """Автору доступна форма комментария."""
    response = author_client.get(detail_url)

    assert 'form' in response.context
    assert isinstance(response.context['form'], CommentForm)
