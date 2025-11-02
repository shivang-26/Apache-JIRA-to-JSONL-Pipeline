# src/scrape_runner.py
import argparse
import os
import json
from tqdm import tqdm
import jsonlines
import logging

from jira_client import JiraClient
from transform import issue_to_record
from utils import jitter_sleep

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

CHECKPOINT_DIR = 'checkpoints'


def load_checkpoint(project):
    os.makedirs(CHECKPOINT_DIR, exist_ok=True)
    path = os.path.join(CHECKPOINT_DIR, f"{project}.ckpt")
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return { 'last_startAt': 0, 'processed': [] }


def save_checkpoint(project, ckpt):
    path = os.path.join(CHECKPOINT_DIR, f"{project}.ckpt")
    with open(path, 'w') as f:
        json.dump(ckpt, f)


def run_for_project(client, project, out_path, start_at=0, max_results=50):
    jql = f'project = {project} ORDER BY created ASC'
    ckpt = load_checkpoint(project)
    start = ckpt.get('last_startAt', start_at)
    processed = set(ckpt.get('processed', []))
    
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    
    # Fields we want to fetch from JIRA
    fields = [
        'summary', 'status', 'priority', 'reporter', 'assignee',
        'labels', 'created', 'updated', 'description', 'comment',
        'project', 'issuetype', 'resolution', 'components'
    ]

    with jsonlines.open(out_path, mode='a', flush=True) as writer:
        with tqdm(desc=f"Scraping {project}", unit="issues") as pbar:
            while True:
                try:
                    # Fetch a batch of issues
                    resp = client.search_issues(
                        jql,
                        start_at=start,
                        max_results=min(max_results, 50),  # Limit max results per request
                        fields=fields
                    )
                    
                    issues = resp.get('issues', [])
                    total = resp.get('total', 0)
                    
                    # Update progress bar total if this is the first request
                    if pbar.total is None and total > 0:
                        pbar.total = total
                        pbar.update(start)  # Update progress to where we left off
                    
                    if not issues:
                        logger.info("No more issues to process")
                        break

                    # Process each issue in the batch
                    for issue in issues:
                        key = issue.get('key')
                        if key in processed:
                            logger.debug("Skipping already processed issue: %s", key)
                            continue
                            
                        try:
                            rec = issue_to_record(issue)
                            writer.write(rec)
                            processed.add(key)
                            pbar.update(1)  # Update progress
                        except Exception as e:
                            logger.error("Error processing issue %s: %s", key, str(e), exc_info=True)
                            continue
                    
                    # Update checkpoint after each successful batch
                    start += len(issues)
                    ckpt['last_startAt'] = start
                    ckpt['processed'] = list(processed)
                    save_checkpoint(project, ckpt)
                    
                    # Small delay between batches to be nice to the server
                    jitter_sleep(base=1, max_sleep=3)
                    
                    # Check if we've processed all issues
                    if start >= total:
                        logger.info("Reached end of issues for project %s", project)
                        break
                        
                except KeyboardInterrupt:
                    logger.info("Received keyboard interrupt, saving progress...")
                    break
                    
                except Exception as e:
                    logger.error("Error in run_for_project: %s", str(e), exc_info=True)
                    logger.info("Waiting before retry...")
                    jitter_sleep(base=5, max_sleep=30)
                    continue

    logger.info('Finished processing project %s. Processed %d issues.', project, len(processed))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--projects', nargs='+', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    client = JiraClient()
    for p in args.projects:
        run_for_project(client, p, args.out)

if __name__ == '__main__':
    main()
