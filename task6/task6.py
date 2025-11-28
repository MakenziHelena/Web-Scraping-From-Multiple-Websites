import requests
import pandas as pd
from collections import defaultdict
from urllib.parse import urljoin

# Download the JSON data
json_url = "https://icml.cc/static/virtual/data/icml-2025-orals-posters.json"
response = requests.get(json_url)
data = response.json()

# Process papers
master_data = []
first_author_papers = defaultdict(list)
all_author_papers = defaultdict(list)

for paper in data['results']:
    # Extract basic info
    paper_id = paper.get('id', '')
    title = paper.get('name', '')
    abstract = paper.get('abstract', '')
    url = urljoin('https://icml.cc/', paper.get('virtualsite_url', f'/virtual/2025/poster/{paper_id}'))
    
    # Process authors
    authors = [author['fullname'] for author in paper.get('authors', [])]
    first_author = authors[0] if authors else ''
    other_authors = authors[1:] if len(authors) > 1 else []
    
    # Add to master data
    master_data.append([title, first_author, url, abstract] + other_authors)
    
    # Update author indices
    if first_author:
        first_author_papers[first_author].append(title)
    for author in authors:
        all_author_papers[author].append(title)

# Function to save TSV files
def save_tsv(data, filename, header=None):
    df = pd.DataFrame(data)
    if header:
        df.to_csv(filename, sep='\t', index=False, header=header)
    else:
        df.to_csv(filename, sep='\t', index=False, header=False)

# 1. Save master papers file
save_tsv(master_data, 'icml2025_papers_master.tsv')

# 2. Save first author summary
first_author_data = []
for author, papers in first_author_papers.items():
    first_author_data.append([author, len(papers)] + papers)
save_tsv(first_author_data, 'icml2025_first_authors.tsv')

# 3. Save all authors summary
all_author_data = []
for author, papers in all_author_papers.items():
    all_author_data.append([author, len(papers)] + papers)
save_tsv(all_author_data, 'icml2025_all_authors.tsv')

print("Successfully created all TSV files!")