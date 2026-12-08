select author_id, author_name from {{ ref('stg_authors') }}
