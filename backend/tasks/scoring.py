from datetime import date
from dateutil.parser import parse as parse_date
from typing import List, Dict, Tuple, Optional

# Default weights (configurable)
DEFAULT_WEIGHTS = {
    'urgency': 0.4,
    'importance': 0.35,
    'effort': 0.15,
    'dependency': 0.1,
}

# Strategy presets
STRATEGIES = {
    'smart': DEFAULT_WEIGHTS,
    'fastest': {'urgency': 0.2, 'importance': 0.2, 'effort': 0.5, 'dependency': 0.1},
    'impact': {'urgency': 0.15, 'importance': 0.65, 'effort': 0.1, 'dependency': 0.1},
    'deadline': {'urgency': 0.7, 'importance': 0.15, 'effort': 0.05, 'dependency': 0.1},
}

def safe_parse_date(val: Optional[str]) -> Optional[date]:
    if not val:
        return None
    try:
        return parse_date(val).date()
    except Exception:
        return None

def detect_cycles(tasks: List[Dict]) -> Tuple[bool, List[List[int]]]:
    """Detect cycles in dependency graph. Returns (has_cycle, list_of_cycles)
    Using DFS to find cycles."""
    graph = {t.get('id', i): list(t.get('dependencies', [])) for i, t in enumerate(tasks)}
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {n: WHITE for n in graph}
    parent = {}
    cycles = []

    def dfs(u):
        color[u] = GRAY
        for v in graph.get(u, []):
            if v not in graph:
                continue
            if color[v] == WHITE:
                parent[v] = u
                found = dfs(v)
                if found:
                    return True
            elif color[v] == GRAY:
                # found cycle, reconstruct
                cur = u
                cycle = [v]
                while cur != v:
                    cycle.append(cur)
                    cur = parent.get(cur, v)
                cycle.reverse()
                cycles.append(cycle)
                return True
        color[u] = BLACK
        return False

    has_cycle = False
    for node in graph:
        if color[node] == WHITE:
            parent[node] = None
            if dfs(node):
                has_cycle = True
    return has_cycle, cycles

def normalize(value, min_v, max_v):
    if value is None:
        return 0.0
    if min_v == max_v:
        return 0.0
    return max(0.0, min(1.0, (value - min_v) / (max_v - min_v)))

def compute_scores(tasks: List[Dict], strategy: str = 'smart', now: Optional[date]=None) -> Tuple[List[Dict], Dict]:
    """Compute a priority score for each task and return tasks with score and explanation."""
    if now is None:
        now = date.today()
    weights = STRATEGIES.get(strategy, DEFAULT_WEIGHTS)

    # Preprocess: parse dates and fill defaults
    processed = []
    for i, t in enumerate(tasks):
        tid = t.get('id', i)
        title = t.get('title', f'Task {tid}')
        due = safe_parse_date(t.get('due_date'))
        est = t.get('estimated_hours')
        imp = t.get('importance')
        deps = t.get('dependencies') or []
        processed.append({'id': tid, 'title': title, 'due': due, 'estimated_hours': est, 'importance': imp, 'dependencies': deps, 'raw': t})

    # Detect cycles
    has_cycle, cycles = detect_cycles(processed)

    # For numerical scaling, gather ranges
    # urgency: days until due (negative if past due)
    days_list = []
    importance_list = []
    effort_list = []
    for p in processed:
        if p['due'] is None:
            # treat as far in future
            days = 3650
        else:
            days = (p['due'] - now).days
        days_list.append(days)
        importance_list.append(p['importance'] if p['importance'] is not None else 5)
        effort_list.append(p['estimated_hours'] if p['estimated_hours'] is not None else 8)

    min_days, max_days = min(days_list), max(days_list)
    min_imp, max_imp = min(importance_list), max(importance_list)
    min_eff, max_eff = min(effort_list), max(effort_list)

    results = []
    for p in processed:
        # Urgency score: tasks due sooner -> higher urgency
        if p['due'] is None:
            days = 3650
        else:
            days = (p['due'] - now).days
        # convert days to urgency: past-due should be > 1
        # Map days to a 0..1 urgency where smaller days => larger urgency
        # We'll invert normalized days and square to emphasize near-deadline
        norm_days = normalize(days, min_days, max_days)
        urgency = 1.0 - norm_days
        if days < 0:
            # Past-due boost
            urgency = min(1.0, urgency + 0.35)

        importance = ((p['importance'] if p['importance'] is not None else 5) - min_imp) / max(1, (max_imp - min_imp))
        # effort: lower estimated_hours -> higher quick-win score
        est = p['estimated_hours'] if p['estimated_hours'] is not None else 8
        effort_score = 1.0 - normalize(est, min_eff, max_eff)

        # dependency score: if others depend on this task, it's more important
        dependents = sum(1 for q in processed if p['id'] in (q.get('dependencies') or []))
        dep_score = min(1.0, dependents / max(1, len(processed)))

        # Weighted sum
        score = (weights['urgency'] * urgency +
                 weights['importance'] * importance +
                 weights['effort'] * effort_score +
                 weights['dependency'] * dep_score)

        # Explanation
        reasons = []
        if days < 0:
            reasons.append(f'Past due by {-days} days')
        else:
            reasons.append(f'Due in {days} days' if p['due'] else 'No due date')
        reasons.append(f'Importance: {p.get("importance") or 5}/10')
        reasons.append(f'Estimated hours: {est}')
        if dep_score > 0:
            reasons.append(f'Blocks {dependents} other task(s)')

        results.append({
            'id': p['id'],
            'title': p['title'],
            'score': round(float(score), 4),
            'urgency': round(float(urgency), 4),
            'importance': round(float(importance), 4),
            'effort': round(float(effort_score), 4),
            'dependency': round(float(dep_score), 4),
            'explanation': '; '.join(reasons),
            'raw': p['raw']
        })

    # Sort by score desc
    results.sort(key=lambda x: x['score'], reverse=True)

    # Attach cycle info if any
    meta = {'has_cycle': has_cycle, 'cycles': cycles}

    return results, meta
