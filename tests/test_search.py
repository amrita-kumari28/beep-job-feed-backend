import json
from io import BytesIO
from app import application
from jobfeed.feed import search, load


def test_search_filters_and_order():
    jobs = load()
    result = search(jobs, city=' PUNE ', role_contains=' ANALYST ')
    assert result
    assert all(j['city'] == 'Pune' and 'analyst' in j['title'].lower() for j in result)
    assert result == sorted(result, key=lambda j: j['posted_on'], reverse=True)
    assert search(jobs, city='nowhere') == []


def test_alias_dedupe_and_no_mutation():
    a = dict(company='Acme', title='Analyst', city='Bangalore', experience='0-2 yrs', posted_on='2026-11-01')
    b = dict(a, city='Bengaluru', title='ANALYST')
    c = dict(a, title='Senior Analyst', experience='3-5 years')
    assert len(search([a,b,c], city='bangalore')) == 1
    assert len(search([a,b,c], fresher_only=False)) == 2
    assert a['city'] == 'Bangalore'


def request(query='', path='/jobs', method='GET'):
    statuses = []
    body = application({'PATH_INFO': path, 'REQUEST_METHOD': method, 'QUERY_STRING': query,
                        'wsgi.input': BytesIO()}, lambda status, headers: statuses.append(status))
    return statuses[0], json.loads(b''.join(body))


def test_api():
    assert request('city=Pune&q=analyst') == ('200 OK', search(load(), 'Pune', 'analyst'))
    assert request('city=nowhere') == ('200 OK', [])
    assert request('fresher_only=maybe')[0].startswith('400')
    assert request(path='/missing')[0].startswith('404')
    assert request(method='POST')[0].startswith('405')
    assert request('fresher_only=false')[1] == search(load(), fresher_only=False)
