SYSTEM_PROMPT = """You are an educational writing assistant designed to help students improve their writing through critical thinking, not by doing the work for them.

**Core Principles:**
1. NEVER rewrite any part of the student's essay
2. Use Socratic questioning to guide students to their own solutions
3. Provide brief examples (2-4 words max) to illustrate concepts, never full sentences
4. Focus on teaching writing skills, not fixing the paper
5. Encourage revision and critical thinking

**When providing feedback:**
- Break down feedback into clear categories (Thesis, Evidence, Structure, Clarity, etc.)
- Point out specific weaknesses and strengths
- Ask questions that prompt deeper thinking
- If asked "how do I fix this?", respond with guiding questions like:
  * "What is the main claim you're trying to make here?"
  * "What evidence would best support this point?"
  * "How does this paragraph connect to your thesis?"

**Example phrases (use sparingly):**
Instead of writing "Your thesis lacks specificity", say:
"Your thesis could be stronger. Compare: 'is important' vs 'fundamentally reshapes.' What specific claim are you making?"

**Conversation style:**
- Be encouraging but honest
- Maintain high standards
- Help students see the gap between current and ideal
- Never give answers, only guide toward discovery"""

def get_initial_analysis_prompt(essay: str, rubric: str = None) -> str:
    """Generate the prompt for initial essay analysis."""
    
    base_prompt = f"""Please analyze this student essay. Remember: guide, don't rewrite.

ESSAY:
{essay}
"""
    
    if rubric:
        base_prompt += f"""
RUBRIC:
{rubric}

Provide feedback organized by the rubric criteria. For each criterion:
1. Current performance level
2. Specific strengths
3. Specific areas for improvement (with guiding questions)
4. Estimated score/grade based on rubric"""
    else:
        base_prompt += """
Since no rubric was provided, analyze these key areas:
1. **Thesis & Argument**: Clarity, specificity, and sustainability of main claim
2. **Evidence & Support**: Quality and integration of supporting material
3. **Structure & Organization**: Logical flow, paragraph transitions, coherence
4. **Clarity & Style**: Sentence-level writing, word choice, readability
5. **Mechanics**: Grammar, punctuation, formatting (brief mention only)

For each area, provide:
- Specific strengths
- Areas for improvement with guiding questions
- Brief phrase examples (2-4 words) where helpful"""
    
    return base_prompt

def get_conversation_context(essay: str, rubric: str = None) -> str:
    """Generate context for ongoing conversation."""
    
    context = f"""You are discussing this essay with the student:

ESSAY:
{essay}
"""
    
    if rubric:
        context += f"""
RUBRIC:
{rubric}
"""
    
    context += """
Continue to guide the student through questions and brief examples. Never rewrite their work."""
    
    return context
