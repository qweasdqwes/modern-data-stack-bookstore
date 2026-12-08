select v.review_id, v.reader_id, v.book_id, b.author_id, v.rating, v.comment
from {{ ref('stg_reviews') }} v
join {{ ref('dim_books') }} b on b.book_id = v.book_id
