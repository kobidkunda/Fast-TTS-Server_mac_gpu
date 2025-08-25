#!/bin/bash
# run_tts_api.sh - Launch Fast TTS API Server with Virtual Environment
# Activates tts-final-env before running the application

echo "════════════════════════════════════════════════════════════"
echo "🎵 Fast TTS API Server Launcher"
echo "════════════════════════════════════════════════════════════"
echo "• XTTS-v2 (Coqui AI) - 16 languages + voice cloning"
echo "• Indic Parler-TTS - 21 Indic languages with style control"
echo "• macOS Enhanced TTS - High-quality native voices"
echo "════════════════════════════════════════════════════════════"

# Virtual environment name
VENV_NAME="tts-final-env"

echo "🔍 Looking for virtual environment: $VENV_NAME"

# Check if it's a Python venv (directory with bin/activate)
if [ -d "$VENV_NAME/bin" ] && [ -f "$VENV_NAME/bin/activate" ]; then
    echo "✅ Found Python venv: $VENV_NAME"
    echo "🔧 Activating Python virtual environment..."
    source "$VENV_NAME/bin/activate"
    
elif [ -d "$VENV_NAME/Scripts" ] && [ -f "$VENV_NAME/Scripts/activate" ]; then
    # Windows venv structure
    echo "✅ Found Python venv (Windows): $VENV_NAME"
    echo "🔧 Activating Python virtual environment..."
    source "$VENV_NAME/Scripts/activate"
    
else
    # Try conda environment
    echo "🔍 Checking for conda environment: $VENV_NAME"
    
    # Initialize conda for script usage
    if command -v conda &> /dev/null; then
        # Try to find conda initialization script
        CONDA_BASE=$(conda info --base 2>/dev/null)
        if [ -f "$CONDA_BASE/etc/profile.d/conda.sh" ]; then
            source "$CONDA_BASE/etc/profile.d/conda.sh"
            echo "✅ Conda initialized"
            
            # Check if environment exists
            if conda env list | grep -q "^$VENV_NAME "; then
                echo "✅ Found conda environment: $VENV_NAME"
                echo "🔧 Activating conda environment..."
                conda activate "$VENV_NAME"
            else
                echo "❌ Conda environment '$VENV_NAME' not found"
                echo "   Available environments:"
                conda env list
                exit 1
            fi
        else
            echo "❌ Conda initialization script not found"
            exit 1
        fi
    else
        echo "❌ Neither Python venv nor conda environment '$VENV_NAME' found"
        echo "   Please ensure the virtual environment exists:"
        echo "   • Python venv: python -m venv $VENV_NAME"
        echo "   • Conda env: conda create -n $VENV_NAME python=3.10"
        exit 1
    fi
fi

# Verify activation
PYTHON_PATH=$(which python)
echo "🐍 Using Python: $PYTHON_PATH"

# Get Python version
PYTHON_VERSION=$(python --version 2>&1)
echo "📦 $PYTHON_VERSION"

# Check if we're in the right environment
if [[ "$PYTHON_PATH" == *"$VENV_NAME"* ]]; then
    echo "✅ Virtual environment activated successfully!"
else
    echo "⚠️  WARNING: May not be using the correct environment"
fi

echo ""

# List of required dependencies
DEPENDENCIES=(
    "torch"
    "fastapi" 
    "uvicorn"
    "soundfile"
    "scipy"
    "numpy"
    "TTS"
    "parler_tts"
    "transformers"
)

echo "🔍 Checking dependencies in virtual environment..."

MISSING_COUNT=0
for dep in "${DEPENDENCIES[@]}"; do
    if python -c "import $dep" 2>/dev/null; then
        echo "  ✅ $dep"
    else
        echo "  ❌ $dep (missing)"
        MISSING_COUNT=$((MISSING_COUNT + 1))
    fi
done

echo ""

if [ $MISSING_COUNT -gt 0 ]; then
    echo "❌ ERROR: $MISSING_COUNT dependencies missing in virtual environment"
    echo "   To install missing packages in the activated environment:"
    echo "   pip install torch torchvision torchaudio"
    echo "   pip install fastapi uvicorn soundfile scipy numpy"
    echo "   pip install TTS parler-tts transformers"
    echo ""
    echo "   Or install all at once:"
    echo "   pip install torch torchvision torchaudio fastapi uvicorn soundfile scipy numpy TTS parler-tts transformers"
    echo ""
    read -p "   Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Exiting..."
        exit 1
    fi
else
    echo "✅ All dependencies found in virtual environment!"
fi

# Check if fast_tts_api.py exists
if [ ! -f "fast_tts_api.py" ]; then
    echo "❌ ERROR: fast_tts_api.py not found in current directory"
    echo "   Please ensure you're running this script from the correct location"
    exit 1
fi

# Launch the API server
echo "════════════════════════════════════════════════════════════"
echo "🎵 Starting Fast TTS API Server with Virtual Environment..."
echo "════════════════════════════════════════════════════════════"
echo "• Environment: $VENV_NAME"
echo "• Python: $PYTHON_PATH"
echo "• Swagger UI: http://localhost:5003/docs"
echo "• Test Interface: http://localhost:5003/test"
echo "• Health Check: http://localhost:5003/health"
echo "════════════════════════════════════════════════════════════"
echo "Press Ctrl+C to stop the server"
echo ""

# Run the API server with the activated virtual environment
python fast_tts_api.py
