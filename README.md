# Apache JIRA to JSONL Pipeline
[![GitHub](https://img.shields.io/badge/Repository-GitHub-brightgreen)](https://github.com/shivang-26/Apache-JIRA-to-JSONL-Pipeline)

*Created by [Shivang](https://github.com/shivang-26) (vats.jshivang@gmail.com)*

A robust and fault-tolerant pipeline for extracting public issue data from Apache's JIRA projects and converting it into a JSONL format suitable for LLM training and analysis.

## 🚀 Features

- **Resilient Data Collection**: Built-in retry logic with exponential backoff
- **Checkpointing**: Resume from where you left off if the process is interrupted
- **Efficient Processing**: Batch processing with progress tracking
- **Comprehensive Data**: Captures issues, comments, and metadata
- **Container Support**: Ready for Docker deployment

## 🛠️ Setup

### Prerequisites
- Python 3.10+
- pip (Python package manager)
- (Optional) Docker for containerized execution

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-directory>
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # Linux/Mac
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 🏗️ Architecture

### Components

1. **JiraClient (`jira_client.py`)**
   - Handles all JIRA API interactions
   - Implements request retries with exponential backoff
   - Manages rate limiting and timeouts

2. **Data Transformer (`transform.py`)**
   - Converts JIRA API responses to standardized JSONL format
   - Handles HTML-to-text conversion
   - Normalizes data structures

3. **Scraper Runner (`scrape_runner.py`)**
   - Orchestrates the scraping process
   - Manages checkpoints and progress tracking
   - Handles project iteration and error recovery

### Data Flow
```
JIRA API → JiraClient → Data Transformer → JSONL File
                     ↑                    ↑
                     └── Checkpointing ──┘
```

## 🏃‍♂️ Usage

### Basic Usage

```bash
python src/scrape_runner.py --projects HADOOP SPARK KAFKA --out ./data/issues.jsonl
```

### Command Line Arguments

- `--projects`: One or more JIRA project keys (e.g., HADOOP, SPARK)
- `--out`: Output JSONL file path
- `--log-level`: Set log level (DEBUG, INFO, WARNING, ERROR)

### Docker Usage

```bash
# Build the image
docker build -t jira-scraper .

# Run the container
docker run --rm -v $(pwd)/data:/app/data jira-scraper \
  python src/scrape_runner.py --projects HADOOP --out /app/data/issues.jsonl
```

## 🛡️ Edge Cases Handled

1. **Network Issues**
   - Connection timeouts
   - SSL handshake failures
   - Temporary network unavailability

2. **API Limitations**
   - Rate limiting (429 responses)
   - Pagination handling
   - Incomplete or malformed responses

3. **Data Quality**
   - Missing or null fields
   - HTML content in descriptions/comments
   - Large text handling

4. **Process Management**
   - Graceful shutdown on interrupt (Ctrl+C)
   - Checkpointing for resumable operation
   - Memory management for large datasets

## ⚡ Optimization Decisions

1. **Batch Processing**
   - Processes issues in configurable batches
   - Reduces memory usage
   - Enables progress tracking

2. **Selective Field Fetching**
   - Only requests necessary fields from JIRA
   - Reduces response size and processing time

3. **Efficient Storage**
   - Uses JSONL format for streaming writes
   - Enables line-by-line processing
   - Supports appending new data

4. **Concurrency Control**
   - Single-threaded by default for reliability
   - Configurable batch sizes for tuning
   - Rate limiting to respect API constraints

## 🚀 Future Improvements

### Performance
- [ ] Add parallel processing for independent operations
- [ ] Implement request batching for comments
- [ ] Add streaming compression for output files

### Features
- [ ] Support for private JIRA instances with authentication
- [ ] Incremental updates (only fetch new/updated issues)
- [ ] Export to other formats (CSV, Parquet)
- [ ] Web UI for monitoring and control

### Integration
- [ ] Add support for other issue trackers (GitHub, GitLab)
- [ ] Direct database export options
- [ ] Webhook support for real-time updates

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Shivang**  
📧 Email: [vats.jshivang@gmail.com](mailto:vats.jshivang@gmail.com)  
💻 GitHub: [@shivang-26](https://github.com/shivang-26)  
🔗 Project Repository: [Apache-JIRA-to-JSONL-Pipeline](https://github.com/shivang-26/Apache-JIRA-to-JSONL-Pipeline)

## 🤝 Contributing

1. Fork the [repository](https://github.com/shivang-26/Apache-JIRA-to-JSONL-Pipeline)
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📚 Resources

- [JIRA REST API Documentation](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
- [JSONL Format Specification](http://jsonlines.org/)
- [Python `requests` Library](https://docs.python-requests.org/)

## 🙏 Acknowledgments

- The Apache Software Foundation for providing public access to their JIRA instance
- The open-source community for the libraries that made this project possible

---
*Maintained by Shivang (vats.jshivang@gmail.com)*
