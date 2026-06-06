# MCP Chat - Beginner's Guide

Welcome! MCP Chat is a simple tool that lets you have conversations with AI right from your computer's command line. Think of it like having a smart assistant that can read documents and help you with tasks using plain text commands.

## What is MCP Chat?

MCP Chat is a chat application that runs in your terminal (command line). It connects to Anthropic's Claude AI so you can:
- Have natural conversations with an AI assistant
- Ask it to read and analyze documents
- Give it specific commands to perform tasks
- Get help with writing, analysis, and more

**Best of all:** You don't need to be a programmer to use it! If you can type, you can use MCP Chat.

---

## Quick Start Guide (Get Running in 5 Minutes)

### What You'll Need Before Starting

1. **Python** (a programming language) - version 3.10 or higher
   - Don't have it? Download from [python.org](https://python.org)
   - Not sure if you have it? Open your terminal and type: `python --version`

2. **An Anthropic API Key** (like a password for accessing Claude AI)
   - Get one free at [console.anthropic.com](https://console.anthropic.com)
   - It's free to sign up and try
   - Keep this key safe - it's like a password!

### Step 1: Set Up Your API Key

1. Go to your project folder (where you downloaded MCP Chat)
2. Create a file named `.env` (if it doesn't exist)
3. Add this line to the file:
   ```
   ANTHROPIC_API_KEY="your-actual-api-key-here"
   ```
4. Save the file
5. Replace `your-actual-api-key-here` with your actual key from Anthropic

### Step 2: Install the Program

Choose one of these methods (pick the one that feels easier):

#### Method A: The Easy Way (Recommended)
```bash
pip install uv
uv venv
source .venv/bin/activate  # Windows users: .venv\Scripts\activate
uv pip install -e .
uv run main.py
```

#### Method B: The Standard Way
```bash
python -m venv .venv
source .venv/bin/activate  # Windows users: .venv\Scripts\activate
pip install anthropic python-dotenv prompt-toolkit "mcp[cli]>=1.8.0"
python main.py
```

### Step 3: Start Chatting!

After running the last command, you'll see a prompt like this:
```
>
```

Just type your message and press Enter! The AI will respond.

---

## Basic Usage Examples

### Example 1: Simple Conversation

**What you type:**
```
> Hello! Can you help me write a polite email to my boss?
```

**What happens:**
[The AI responds with a draft email you can use]

**Screenshot description:** You see a simple text prompt `>` where you type your message. Below it, the AI's response appears in plain text, formatted nicely.

---

### Example 2: Ask About a Document

**What you type:**
```
> What are the main points in @deposition.md?
```

**What happens:**
[The AI reads the document and summarizes the key points]

**Screenshot description:** Your message with the `@` symbol appears, followed by the AI's summary of the document content.

---

### Example 3: Use a Command

**What you type:**
```
> /summarize deposition.md
```

**What happens:**
[The AI runs a special summary command on your document]

**Screenshot description:** The command with `/` prefix is shown, and the AI provides a structured summary of the document.

**Pro tip:** Press the Tab key after typing `/` to see available commands!

---

## Common Use Cases

### 1. Document Summarization
**Perfect for:** When you have a long document and need to quickly understand it.

**How to do it:**
- Upload your document to the project (see tutorial below)
- Type: `@your-document-name` in your question
- Ask: "What's this document about?"

**Example scenario:** You have a 20-page report and need a 2-paragraph summary for your team meeting.

---

### 2. Writing Assistance
**Perfect for:** Emails, reports, blog posts, or any writing task.

**How to do it:**
- Just ask: "Help me write an email about..."
- Or: "Rewrite this paragraph to sound more professional: [paste text]"

**Example scenario:** You need to respond to a client but aren't sure how to phrase it politely.

---

### 3. Research Help
**Perfect for:** Understanding complex topics or getting explanations.

**How to do it:**
- Ask: "Explain [topic] like I'm 12 years old"
- Or: "What are the pros and cons of [topic]?"

**Example scenario:** You're reading about a new technology and want a simple explanation.

---

### 4. Content Analysis
**Perfect for:** Extracting information from documents or text.

**How to do it:**
- Reference a document: `@document-name`
- Ask specific questions: "What are the deadlines mentioned?"

**Example scenario:** You have a contract and need to find all the dates and deadlines.

---

## Step-by-Step Tutorials

### Tutorial 1: Your First Conversation

**Time needed:** 2 minutes

1. Open your terminal/command prompt
2. Navigate to the MCP Chat folder
3. Run the startup command (from Quick Start)
4. Wait for the `>` prompt to appear
5. Type: `Hi! What can you help me with?`
6. Press Enter
7. Read the response
8. Try another question!

**What you'll learn:** How to start a conversation and interact with the AI.

---

### Tutorial 2: Adding a Document

**Time needed:** 5 minutes

1. Open `mcp_server.py` in a text editor
2. Find the `docs` dictionary (it looks like: `docs = {`)
3. Add your document as a new entry — the key is the document name and the value is the content:
   ```python
   "test.txt": "Your document content goes here.",
   ```
4. Save the file
5. Restart MCP Chat
6. Type: `What's in @test.txt?`

**What you'll learn:** How to make your documents available to the AI.

---

### Tutorial 3: Using Commands

**Time needed:** 3 minutes

1. Start MCP Chat
2. Type `/` and press Tab
3. Look at the available commands that appear
4. Try one: `/format deposition.md`
5. See the results

**What you'll learn:** How to use special commands for specific tasks.

---

## FAQ (Frequently Asked Questions)

### Q: Do I need to know how to code?
**A:** No! MCP Chat is designed for everyone. If you can type and follow simple instructions, you can use it.

---

### Q: Is it free to use?
**A:** The software itself is free. However, using the Anthropic API (the AI) costs money based on usage. New users often get free credits to start.

---

### Q: What if I make a mistake?
**A:** No problem! Just type a new message to continue the conversation. You can always restart the program by closing it and running the startup command again.

---

### Q: Can I use it with my own documents?
**A:** Yes! You can add text files for the AI to read. See Tutorial 2 above for how to do this.

---

### Q: What's the difference between `@` and `/`?
**A:**
- `@` is for referencing documents (like saying "look at this file")
- `/` is for running special commands (like giving a specific instruction)

---

### Q: Is my data private?
**A:** Your conversations are sent to Anthropic's servers to process. Read Anthropic's privacy policy for details. Don't share sensitive personal information.

---

### Q: Can I use this on Windows?
**A:** Yes! The setup instructions include Windows-specific commands. The only difference is activating the virtual environment (use `.venv\Scripts\activate` instead of `source .venv/bin/activate`).

---

### Q: What if the terminal looks scary?
**A:** Don't worry! The terminal is just a text-based interface. You only need to type commands and read text - no special skills required.

---

### Q: Can I change which AI model it uses?
**A:** Yes! Add this to your `.env` file:
   ```
   CLAUDE_MODEL=claude-sonnet-4-5
   ```
   You can use different Claude model names.

---

## Glossary of Terms

### API Key
Think of this like a password that lets MCP Chat talk to the AI. You get it from Anthropic's website.

### Anthropic
The company that makes Claude (the AI). They provide the service that MCP Chat connects to.

### Claude
The AI model (like GPT) that you're chatting with. It's made by Anthropic.

### Command Line / Terminal
A text-based interface on your computer where you type commands instead of clicking buttons. It might look intimidating, but it's just another way to use your computer.

### Document Retrieval
When the AI reads and understands a file you specify (using the `@` symbol).

### Environment Variables
Settings stored in a special file (`.env`) that the program reads when it starts. Think of it like configuration settings.

### MCP (Model Context Protocol)
The technical name for the system that connects the chat program to different tools. You don't need to understand the details - just know it makes everything work together!

### Prompt
The message or question you type to the AI.

### Python
A programming language that MCP Chat is built with. You need it installed on your computer to run MCP Chat.

### Virtual Environment
A separate space on your computer where the program's dependencies are kept. It keeps things organized and prevents conflicts with other software.

---

## Getting Help

### If You Get Stuck

1. **Check the error message** - Read what it says carefully
2. **Make sure Python is installed** - Type `python --version` in your terminal
3. **Verify your API key** - Ensure it's in the `.env` file correctly
4. **Restart the program** - Sometimes that fixes weird issues

### Common Error Messages

**"API key not found"**
- Your `.env` file is missing or the API key isn't set correctly
- Solution: Create/edit `.env` and add your API key

**"Module not found"**
- The program isn't installed correctly
- Solution: Run the installation steps again from the Quick Start

**"Permission denied"**
- You might not have permission to access files
- Solution: Make sure you're in the correct project folder

---

## Tips for Best Results

1. **Be specific** - The more details you give, the better the response
2. **Use clear language** - Simple, direct questions work best
3. **Break big tasks into smaller ones** - Instead of "Analyze this entire report," try "What are the main sections?" then ask follow-ups
4. **Reference documents when relevant** - Use `@filename` to give the AI context
5. **Experiment with commands** - Try `/` followed by Tab to see what's available

---

## Next Steps

Now that you know the basics:

1. Try having a conversation about a topic you're interested in
2. Add a document and ask questions about it
3. Experiment with different commands
4. Explore what the AI can help you with in your daily work or study

Remember: There's no wrong way to use this. Just start typing and see what happens!

---

## Technical Details (For Curious Users)

If you're interested in how it works under the hood:

- **Main program:** `main.py` - Starts everything up
- **AI connection:** `core/claude.py` - Talks to Anthropic
- **Chat interface:** `core/cli_chat.py` - Handles the conversation
- **Document storage:** `mcp_server.py` - Keeps track of your documents
- **Tool management:** `core/tools.py` - Manages special commands

But remember: You don't need to understand any of this to use MCP Chat effectively!

---

**Enjoy chatting with AI! 🎉**
