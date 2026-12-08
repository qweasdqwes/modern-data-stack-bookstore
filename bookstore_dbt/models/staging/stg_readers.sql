with ranked as (
    select *, row_number() over (
        partition by reader_id order by registered_on desc, full_name, email nulls last
    ) as row_num
    from {{ source('raw_bookstore', 'readers') }}
)
select reader_id, full_name, coalesce(email, 'unknown@example.org') as email,
       cast(registered_on as date) as registered_on
from ranked
where row_num = 1
