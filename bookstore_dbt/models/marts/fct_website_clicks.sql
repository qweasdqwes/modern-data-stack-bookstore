select c.click_id, c.reader_id, c.book_id, b.author_id, c.created_at
from {{ ref('stg_website_clicks') }} c
join {{ ref('dim_books') }} b on b.book_id = c.book_id
