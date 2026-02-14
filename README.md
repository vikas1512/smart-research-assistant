#  Smart Research Assistant v2.0

An intelligent research assistant that leverages cutting-edge AI technologies to conduct comprehensive research on any topic. Built with Streamlit, Groq's Llama 3.1-8B, and Tavily Search API.

##  Project Overview

The Smart Research Assistant v2.0 is a powerful tool that automates the research process by:
- Breaking down complex topics into focused research questions
- Conducting web searches for each question using Tavily Search API
- Synthesizing findings into comprehensive conclusions
- Providing source citations and refinement capabilities

## Key Features

###  **Intelligent Question Generation**
- Uses Groq's Llama 3.1-8B model to generate 3-5 focused research questions
- Breaks down complex topics into manageable sub-topics
- JSON-based response parsing for structured output

###  **Advanced Web Research**
- Integrated Tavily Search API for real-time web search
- Processes multiple sources per question
- Extracts relevant content and maintains source citations
- Caches results for improved performance

###  **AI-Powered Synthesis**
- Combines research findings into coherent conclusions
- Two-stage refinement process for improved clarity
- Maintains factual accuracy while improving readability

###  **Modern Web Interface**
- Built with Streamlit for responsive user experience
- Progress tracking and real-time status updates
- Tabbed interface for organized result viewing
- Debug tools and API status monitoring

###  **Performance Optimizations**
- Smart caching system with TTL (Time To Live)
- Parallel processing capabilities
- Efficient API usage with error handling
- Comprehensive logging system

##  Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Frontend** | Streamlit | Web interface and user interaction |
| **LLM Provider** | Groq API (Llama 3.1-8B) | Question generation and synthesis |
| **Search Engine** | Tavily Search API | Real-time web research |
| **Backend** | Python 3.13 | Core application logic |
| **Environment Management** | Python venv | Dependency isolation |
| **Configuration** | python-dotenv | Environment variable management |
| **Logging** | Python logging | Application monitoring and debugging |

##  Installation & Setup

### Prerequisites
- Python 3.13 or higher
- Groq API key (free tier available)
- Tavily Search API key

### Step 1: Clone and Setup Environment
```bash
# Navigate to project directory
cd /home/nineleaps/Documents/Smart-Research-Assistant

# Activate virtual environment
source tavily-env/bin/activate

# Install dependencies (see requirements.txt)
pip install streamlit groq tavily-python python-dotenv
```

### Step 2: Configure API Keys
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

### Step 3: Run the Application
```bash
streamlit run LLM.py
```

The application will be available at `http://localhost:8501`

## Usage Guide

### Basic Research Flow
1. **Enter Topic**: Input your research topic in the text field
2. **Start Research**: Click the " Start Research" button
3. **View Questions**: Review the auto-generated research questions
4. **Explore Findings**: Navigate through tabbed results for each question
5. **Read Conclusion**: Review the synthesized and refined conclusion

### Advanced Features
- **Cache Management**: Use "Clear Cache" for fresh results
- **API Status**: Monitor connection status in the sidebar
- **Usage Stats**: Track your research query count
- **Debug Mode**: Access raw outputs for troubleshooting

##  Project Architecture

```
Smart Research Assistant v2.0
├── Core Components
│   ├── Question Generator (Groq LLM)
│   ├── Web Researcher (Tavily API)
│   ├── Content Synthesizer (Groq LLM)
│   └── Result Refiner (Groq LLM)
├── User Interface
│   ├── Streamlit Frontend
│   ├── Progress Tracking
│   └── Result Visualization
└── Infrastructure
    ├── Caching System
    ├── Logging Framework
    └── Error Handling
```

## Configuration Options

### Model Settings
- **Model**: `llama-3.1-8b-instant` (configurable)
- **Temperature**: Optimized for different tasks (0.3-0.4)
- **Max Tokens**: Task-specific limits (500-800)

### Caching Settings
- **Question Generation**: Permanent cache
- **Research Results**: 1-hour TTL
- **Synthesis**: Permanent cache

### Search Settings
- **Results per Query**: Top 3 sources
- **Source Types**: Web pages, articles, papers
- **Response Format**: JSON with citations

##  Performance Metrics

- **Question Generation**: ~2-3 seconds
- **Research per Question**: ~3-5 seconds
- **Synthesis**: ~2-3 seconds
- **Total Research Time**: ~15-25 seconds for 5 questions

## Security & Privacy

- **API Keys**: Stored securely in environment variables
- **Data Handling**: No persistent storage of research content
- **Logging**: Application logs only (no user data)
- **Cache**: Local Streamlit cache (session-based)

##  Future Enhancements

### Planned Features
- [ ] Export results to PDF/Word formats
- [ ] Research history and bookmarking
- [ ] Custom question templates
- [ ] Multi-language support
- [ ] Integration with academic databases
- [ ] Collaborative research features

### Technical Improvements
- [ ] Async processing for better performance
- [ ] Database integration for persistent storage
- [ ] API rate limiting and queue management
- [ ] Advanced caching strategies
- [ ] Docker containerization

# Troubleshooting

# Common Issues

**API Connection Errors**
- Verify API keys in `.env` file
- Check internet connectivity
- Confirm API key validity and quota

**Slow Performance**
- Clear cache using sidebar button
- Check API rate limits
- Verify network speed

**Missing Results**
- Ensure topic is specific enough
- Try alternative search terms
- Check Tavily API status

### Debug Information
- Application logs: `smart_research_v2.log`
- Error messages displayed in UI
- API status indicators in sidebar
