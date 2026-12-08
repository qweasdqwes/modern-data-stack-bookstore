select click_id, reader_id, book_id, clicked_at::timestamp as created_at from {{ source('raw_bookstore', 'website_clicks') }}
