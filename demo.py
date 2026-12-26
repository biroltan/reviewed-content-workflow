import json
from pathlib import Path
from src.editorial import EditorialQueue
from report_view import write_report

def run():
    sources=json.loads((Path(__file__).parent/'examples/source.json').read_text())
    queue=EditorialQueue();key,created=queue.enqueue('Synthetic operations review',sources)
    _,duplicate=queue.enqueue('Synthetic operations review',sources)
    queue.draft(key,'A reviewed synthetic operations summary',sources[0]['text'],[{'source_id':sources[0]['id'],'quote':sources[0]['text']}])
    queue.approve(key,'Demo editor');article=queue.export(key)
    target=Path('output/article.html');target.parent.mkdir(exist_ok=True);target.write_text(article,encoding='utf-8')
    result={'job_created':created,'duplicate_created':duplicate,'source_count':len(sources),'reviewer':'Demo editor',
            'state':queue.get(key)['state'],'local_html_characters':len(article),'published_to_cms':False,'model_calls':0}
    write_report('Reviewed Content Workflow','Follow a synthetic bulletin from source evidence to a reviewed local HTML artifact.',
        {'Source records':len(sources),'Review state':'Exported','Duplicate jobs':0,'CMS publications':0},
        ['Create an idempotent job from a source ledger','Validate exact evidence and numeric tokens','Approve the current content fingerprint','Export escaped HTML locally'],result)
    return result

if __name__=='__main__':print(json.dumps(run(),indent=2))
