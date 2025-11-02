# src/transform.py
from dateutil import parser as dateparser
from bs4 import BeautifulSoup


def html_to_text(html):
    if not html:
        return ""
    soup = BeautifulSoup(html, 'html.parser')
    return ' '.join(soup.stripped_strings)


def issue_to_record(issue_json):
    fields = issue_json.get('fields', {})
    key = issue_json.get('key')
    rec = {
        'id': key,
        'project': fields.get('project', {}).get('key'),
        'title': fields.get('summary'),
        'status': fields.get('status', {}).get('name') if fields.get('status') else None,
        'priority': fields.get('priority', {}).get('name') if fields.get('priority') else None,
        'reporter': fields.get('reporter', {}).get('displayName') if fields.get('reporter') else None,
        'assignee': fields.get('assignee', {}).get('displayName') if fields.get('assignee') else None,
        'labels': fields.get('labels') or [],
        'created': fields.get('created'),
        'updated': fields.get('updated'),
        'description': html_to_text(fields.get('description')),
        'comments': [],
        'source_url': f"https://issues.apache.org/jira/browse/{key}",
    }

    comment_field = fields.get('comment')
    if comment_field:
        for c in comment_field.get('comments', []):
            rec['comments'].append({
                'author': c.get('author', {}).get('displayName'),
                'created': c.get('created'),
                'body': html_to_text(c.get('body')),
            })

    # derived: simple heuristic summary
    text_for_summary = rec['title'] + '\n' + (rec['description'] or '')
    rec['derived'] = {
        'summary': (text_for_summary[:512]).replace('\n',' '),
        'qa_pairs': [],
        'labels_for_classification': rec['labels'][:5]
    }

    return rec
