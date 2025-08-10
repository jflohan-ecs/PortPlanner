import zipfile
import os

def create_project_zip():
    # Files to include in the zip
    files_to_include = [
        'app.py',
        'pyproject.toml',
        'replit.md',
        'utils/calculations.py',
        'utils/validators.py', 
        'utils/export.py',
        'utils/llm_assistant.py',
        'utils/bq_generator.py'
    ]
    
    # Check if .streamlit directory exists
    if os.path.exists('.streamlit/config.toml'):
        files_to_include.append('.streamlit/config.toml')
    
    # Create the zip file
    with zipfile.ZipFile('port_infrastructure_analyzer.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add main files
        for file_path in files_to_include:
            if os.path.exists(file_path):
                zipf.write(file_path)
                print(f'Added: {file_path}')
            else:
                print(f'Warning: {file_path} not found')
        
        # Add README
        readme_content = '''# Port Terminal Infrastructure Analyzer

A comprehensive Streamlit application for analyzing and calculating infrastructure requirements for automotive port terminals with LLM integration and Bill of Quantities export.

## Features

- Vessel-driven infrastructure sizing
- Interactive parameter input with contextual help
- LLM-powered category definitions and explanations
- Professional Bill of Quantities export
- Comprehensive analysis and visualization
- Multiple export formats (Excel, BQ, Summary)

## Installation

1. Install Python 3.11+
2. Install dependencies: `pip install streamlit pandas numpy plotly openpyxl openai`
3. Set your OpenAI API key as environment variable: `OPENAI_API_KEY=your_key_here`
4. Run the application: `streamlit run app.py --server.port 5000`

## Usage

1. Navigate through parameter input tabs starting with Vessel Operations
2. Use help buttons (ℹ️) for detailed category explanations
3. Click "Calculate Infrastructure Requirements" to run analysis
4. View results in Results & Analysis section
5. Export professional reports including Bill of Quantities

## Dependencies

- Streamlit: Web application framework
- Pandas & NumPy: Data processing
- Plotly: Interactive visualizations
- OpenPyXL: Excel file generation
- OpenAI: GPT-4o integration for intelligent assistance

## Architecture

The application follows a vessel-driven approach where vessel specifications and operations determine all infrastructure requirements. This ensures accurate sizing based on actual operational needs rather than assumptions.

Built with professional port engineering best practices and industry-standard reporting formats.

## File Structure

- `app.py`: Main Streamlit application
- `utils/calculations.py`: Core calculation engine
- `utils/validators.py`: Parameter validation
- `utils/export.py`: Excel export functionality
- `utils/llm_assistant.py`: OpenAI integration
- `utils/bq_generator.py`: Bill of Quantities generation
- `.streamlit/config.toml`: Streamlit configuration
- `pyproject.toml`: Python dependencies
'''
        
        zipf.writestr('README.md', readme_content)
        print('Added: README.md')
    
    print('\nZip file created successfully: port_infrastructure_analyzer.zip')
    
    # Get file size
    size = os.path.getsize('port_infrastructure_analyzer.zip')
    print(f'File size: {size / 1024:.1f} KB')

if __name__ == "__main__":
    create_project_zip()