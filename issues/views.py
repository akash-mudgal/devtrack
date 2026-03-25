import json
import os
from datetime import datetime

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from issues.models import Reporter, Issue, CriticalIssue, LowPriorityIssue

REPORTERS_FILE = os.path.join(settings.BASE_DIR, 'reporters.json')
ISSUES_FILE = os.path.join(settings.BASE_DIR, 'issues.json')


def _read_json(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)


def _write_json(filepath, data):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


# ─── Reporter views ───────────────────────────────────────────────────────────

@csrf_exempt
def reporters(request):
    if request.method == 'POST':
        return _create_reporter(request)
    if request.method == 'GET':
        return _get_reporters(request)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def _create_reporter(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    reporter = Reporter(
        id=data.get('id'),
        name=data.get('name', ''),
        email=data.get('email', ''),
        team=data.get('team', ''),
    )

    try:
        reporter.validate()
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)

    reporters_list = _read_json(REPORTERS_FILE)
    reporters_list.append(reporter.to_dict())
    _write_json(REPORTERS_FILE, reporters_list)

    return JsonResponse(reporter.to_dict(), status=201)


def _get_reporters(request):
    reporter_id = request.GET.get('id')
    reporters_list = _read_json(REPORTERS_FILE)

    if reporter_id is not None:
        try:
            reporter_id = int(reporter_id)
        except ValueError:
            return JsonResponse({'error': 'Invalid ID'}, status=400)

        for r in reporters_list:
            if r['id'] == reporter_id:
                return JsonResponse(r, status=200)
        return JsonResponse({'error': 'Reporter not found'}, status=404)

    return JsonResponse(reporters_list, safe=False, status=200)


# ─── Issue views ──────────────────────────────────────────────────────────────

@csrf_exempt
def issues(request):
    if request.method == 'POST':
        return _create_issue(request)
    if request.method == 'GET':
        return _get_issues(request)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def _create_issue(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    priority = data.get('priority', '')
    kwargs = {
        'id': data.get('id'),
        'title': data.get('title', ''),
        'description': data.get('description', ''),
        'status': data.get('status', ''),
        'priority': priority,
        'reporter_id': data.get('reporter_id'),
        'created_at': data.get('created_at', str(datetime.now())),
    }

    if priority == 'critical':
        issue = CriticalIssue(**kwargs)
    elif priority == 'low':
        issue = LowPriorityIssue(**kwargs)
    else:
        issue = Issue(**kwargs)

    try:
        issue.validate()
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)

    issues_list = _read_json(ISSUES_FILE)
    issues_list.append(issue.to_dict())
    _write_json(ISSUES_FILE, issues_list)

    response_data = issue.to_dict()
    response_data['message'] = issue.describe()
    return JsonResponse(response_data, status=201)


def _get_issues(request):
    issue_id = request.GET.get('id')
    status_filter = request.GET.get('status')
    issues_list = _read_json(ISSUES_FILE)

    if issue_id is not None:
        try:
            issue_id = int(issue_id)
        except ValueError:
            return JsonResponse({'error': 'Invalid ID'}, status=400)

        for issue in issues_list:
            if issue['id'] == issue_id:
                return JsonResponse(issue, status=200)
        return JsonResponse({'error': 'Issue not found'}, status=404)

    if status_filter is not None:
        issues_list = [i for i in issues_list if i['status'] == status_filter]

    return JsonResponse(issues_list, safe=False, status=200)
