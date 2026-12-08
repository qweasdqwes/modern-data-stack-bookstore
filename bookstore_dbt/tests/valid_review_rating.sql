select review_id from {{ ref('fct_reviews') }}
where rating is null or rating not between 1 and 5
