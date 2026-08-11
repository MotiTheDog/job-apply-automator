from pathlib import Path
from job_apply_automator.core import Job, score_job, read_jobs_csv, import_jobs, rank_jobs, generate_application, write_default_profile


def test_score_healthcare_ai_higher_than_generic():
    good = Job('a','ClaimGlide','AI Engineer','','Remote','healthcare prior auth AI agent python fastapi')
    bad = Job('b','Example','Frontend','','Remote','css html landing page')
    assert score_job(good) > score_job(bad)


def test_import_rank_generate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path('jobs.csv').write_text('id,company,title,url,location,description\na,ClaimGlide,AI Engineer,http://x,Remote,healthcare prior auth AI agent python\n')
    write_default_profile('profile.yaml')
    import_jobs(read_jobs_csv('jobs.csv'))
    ranked = rank_jobs()
    assert ranked[0]['id'] == 'a'
    out = generate_application('a')
    assert (out / 'cover_letter.txt').exists()
    assert (out / 'autofill.json').exists()
