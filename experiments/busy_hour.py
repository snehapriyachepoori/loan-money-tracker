"""How strong must the system be in its busiest hour? A simulation: people ask questions at random moments and wait in a line.
All use numbers are OUR GUESS. A real bank must give the true ones. The time for one answer is a target, not a measurement."""
import heapq, json, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import ai_cost
MONTH_END, BUSY_HOUR = 2, 0.25        # month end has twice the questions; one hour holds a quarter of the day
ANSWER = 7.0                          # seconds the AI server may need for one full answer, if nobody waits
TARGET = 10.0                         # 95 of 100 answers must be ready within this
PAPER_SECONDS, NIGHT_HOURS, PEAK_NIGHT = 13, 6, 0.20   # reading one bill took about 13 s on our laptop; a fifth of the month's papers may come in one night

def wait_95(per_hour, places, hours=200, seed=1):
    """95 of 100 people get the full answer within this many seconds, when 'places' answers can be written at the same time."""
    r, t, free, out = random.Random(seed), 0.0, [0.0] * places, []
    while t < hours * 3600:
        t += r.expovariate(per_hour / 3600); start = max(t, heapq.heappop(free)); end = start + r.uniform(0.6, 1.4) * ANSWER
        heapq.heappush(free, end); out.append(end - t)
    return sorted(out)[int(0.95 * len(out))]

def work():
    out = {}
    for name in ('First version', 'Full bank', 'Bank 10 times larger'):
        people, managers, asks, _ = ai_cost.SIZES[name]; hour = round(managers * asks * MONTH_END * BUSY_HOUR); n = 1
        while hour * ANSWER / 3600 >= n or wait_95(hour, n) > TARGET: n += 1
        papers = round(people * PEAK_NIGHT)
        out[name] = {'questions_busy_hour': hour, 'answers_at_once_needed': n, 'seconds_95_of_100': round(wait_95(hour, n), 1), 'tokens_written_a_second': round(hour * ai_cost.QUESTION[1] / 3600),
                     'papers_busy_night': papers, 'hours_to_read_them_one_by_one': round(papers * PAPER_SECONDS / 3600, 1), 'readers_needed': max(1, -(-papers * PAPER_SECONDS // (NIGHT_HOURS * 3600)))}
    return out

if __name__ == '__main__':
    r = work(); (pathlib.Path(__file__).resolve().parent / 'busy_hour_results.json').write_text(json.dumps(r, indent=1), encoding='utf-8', newline='\n')
    for k, v in r.items(): print(k, v)
    print('Full bank, more places:', {n: round(wait_95(r['Full bank']['questions_busy_hour'], n), 1) for n in range(1, 7)})
