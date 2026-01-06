import re
import pdfplumber
from typing import List
from .models import Question

try:
    import wordsegment
    wordsegment.load()
    HAS_WORDSEGMENT = True
except ImportError:
    HAS_WORDSEGMENT = False


class PDFParser:
    """Parser for Science Bowl question PDFs"""
    
    def parse_pdf(self, pdf_path: str) -> List[Question]:
        """Parse a PDF file and extract questions"""
        questions = []
        
        with pdfplumber.open(pdf_path) as pdf:
            full_text = ""
            for page in pdf.pages:
                full_text += page.extract_text() or ""
        
        questions = self._extract_questions(full_text)
        return questions
    
    def _extract_questions(self, text: str) -> List[Question]:
        """Extract questions from text"""
        questions = []
        
        question_blocks = re.split(r'(TOSS-UP|BONUS)', text, flags=re.IGNORECASE)
        
        for i in range(1, len(question_blocks), 2):
            if i + 1 >= len(question_blocks):
                break
            
            qtype = question_blocks[i]
            content_block = question_blocks[i + 1]
            
            if 'MultipleChoice' not in content_block and 'ShortAnswer' not in content_block:
                question_match = re.match(
                    r'\s*(\d+)\)([A-Z\s]+)–\s*(.+?)(ANSWER:[WXYZ]\)[A-Z\s\-]+)',
                    content_block,
                    re.DOTALL | re.IGNORECASE
                )
            else:
                question_match = re.match(
                    r'\s*(\d+)\)([A-Z\s]+)–\s*(?:MultipleChoice|ShortAnswer|Calculation)?\s*(.+?)(ANSWER:[WXYZ]\)[A-Z\s\-]+)',
                    content_block,
                    re.DOTALL | re.IGNORECASE
                )
            
            if question_match:
                question_num = question_match.group(1)
                category = question_match.group(2).strip() if question_match.group(2) else None
                question_content = question_match.group(3).strip() if question_match.group(3) else ""
                answer_line = question_match.group(4).strip() if question_match.group(4) else ""
                
                if 'ShortAnswer' in content_block and 'MultipleChoice' not in content_block:
                    continue
                
                question = self._parse_question_content_new(
                    qtype, category, question_content, answer_line
                )
                if question:
                    questions.append(question)
        
        return questions
    
    def _parse_question_content_new(
        self, qtype: str, category: str, 
        content: str, answer_line: str
    ) -> Question:
        """Parse question content in the MIT Science Bowl format"""
        if not content or not answer_line:
            return None
        
        question_text = ""
        options = []
        correct_answer = ""
        
        answer_match = re.match(r'ANSWER:\s*([WXYZ])\)(.+)$', answer_line, re.IGNORECASE)
        if not answer_match:
            return None
        
        answer_letter = answer_match.group(1).upper()
        answer_text = answer_match.group(2).strip()
        
        option_pattern = r'([WXYZ])\)\s*([^WXYZ]+?)(?=[WXYZ]\)|ANSWER:|$)'
        option_matches = list(re.finditer(option_pattern, content, re.IGNORECASE))
        
        if len(option_matches) >= 2:
            for match in option_matches:
                letter = match.group(1).upper()
                option_text = match.group(2).strip()
                if option_text:
                    options.append(option_text)
            
            question_text = content
            for match in reversed(option_matches):
                question_text = question_text[:match.start()].strip()
            
            correct_answer = answer_letter
        
        if not question_text or len(options) < 2:
            return None
        
        question_text = re.sub(r'\s+', ' ', question_text).strip()
        question_text = re.sub(r'^(MultipleChoice|Multiple Choice|ShortAnswer|Calculation)\s*', '', question_text, flags=re.IGNORECASE).strip()
        
        def add_spaces(text):
            if not text:
                return text
            
            common_words = [
                'the', 'of', 'and', 'to', 'a', 'in', 'for', 'is', 'on', 'that', 'by',
                'this', 'with', 'are', 'as', 'or', 'which', 'following', 'what',
                'when', 'where', 'how', 'why', 'who', 'all', 'can', 'has', 'have',
                'will', 'would', 'should', 'could', 'may', 'might', 'must', 'shall',
                'an', 'at', 'be', 'been', 'but', 'from', 'had', 'he', 'her', 'him',
                'his', 'if', 'it', 'its', 'not', 'one', 'she', 'so', 'than', 'their',
                'them', 'then', 'there', 'these', 'they', 'was', 'were', 'you',
                'compounds', 'violates', 'octet', 'rule', 'types', 'boundaries',
                'continental', 'convergence', 'oceanic', 'divergence', 'example',
                'following', 'identify', 'multiple', 'choice', 'short', 'answer',
                'sulfur', 'tetrafluoride', 'phosphorus', 'trichloride', 'acid',
                'perchloric', 'nitric', 'sulfuric', 'angle', 'incidence', 'refraction',
                'reflection', 'critical', 'optics', 'vapor', 'pressure', 'surface',
                'tension', 'boiling', 'point', 'liquid', 'solute', 'solution',
                'alps', 'northern', 'italy', 'tectonic', 'highest', 'pka', 'inorganic',
                'always', 'equal', 'properties', 'non', 'volatile', 'dilute'
            ]
            
            scientific_compounds = [
                'sulfur', 'tetrafluoride', 'phosphorus', 'trichloride', 'perchloric',
                'nitric', 'sulfuric', 'continental', 'convergence', 'oceanic',
                'divergence', 'refraction', 'reflection', 'critical'
            ]
            
            text_lower = text.lower()
            result = []
            i = 0
            last_match_end = 0
            
            while i < len(text_lower):
                best_match = None
                best_match_len = 0
                
                all_words = common_words + scientific_compounds
                for word in sorted(all_words, key=len, reverse=True):
                    if text_lower[i:].startswith(word):
                        if len(word) > best_match_len:
                            best_match = word
                            best_match_len = len(word)
                
                if best_match:
                    if result and result[-1] not in [' ', '?', '!', '.', ',', ':', ';', '-', '(']:
                        result.append(' ')
                    result.append(text[i:i+best_match_len])
                    i += best_match_len
                    last_match_end = i
                else:
                    if i < len(text):
                        if result and result[-1] not in [' ', '?', '!', '.', ',', ':', ';', '-', '(']:
                            if text[i].isupper() and i > 0 and text[i-1].islower():
                                result.append(' ')
                        result.append(text[i])
                        i += 1
            
            result_text = ''.join(result)
            result_text = re.sub(r'([a-z])([A-Z])', r'\1 \2', result_text)
            result_text = re.sub(r'\s+', ' ', result_text)
            return result_text.strip()
        
        question_text = add_spaces(question_text)
        for i in range(len(options)):
            options[i] = add_spaces(options[i])
        
        return Question(
            question=question_text,
            options=options,
            correct_answer=correct_answer,
            category=category or qtype
        )
    
    def _parse_question_content(self, content: str, qtype: str) -> Question:
        """Parse individual question content"""
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        
        if not lines:
            return None
        
        question_text = ""
        options = []
        correct_answer = ""
        category = None
        in_question = False
        in_options = False
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            category_match = re.match(r'^[A-Z][A-Z\s]{2,48}[A-Z]$', line)
            if category_match and not in_question and not in_options:
                category = line
                i += 1
                continue
            
            option_match = re.match(r'^([A-E])[\.\)]\s*(.+)$', line, re.IGNORECASE)
            if option_match:
                in_options = True
                in_question = False
                options.append(option_match.group(2).strip())
                i += 1
                continue
            
            answer_match = re.match(r'ANSWER:\s*(.+)$', line, re.IGNORECASE)
            if answer_match:
                correct_answer = answer_match.group(1).strip()
                i += 1
                continue
            
            if not in_options and not answer_match:
                if question_text:
                    question_text += " " + line
                else:
                    question_text = line
                in_question = True
                i += 1
            else:
                i += 1
        
        if not question_text or not options or not correct_answer:
            return None
        
        if len(options) < 2:
            return None
        
        question_text = re.sub(r'\s+', ' ', question_text).strip()
        
        return Question(
            question=question_text,
            options=options,
            correct_answer=correct_answer,
            category=category or qtype
        )
    
    def _fallback_parse(self, text: str) -> List[Question]:
        """Fallback parsing method for different PDF formats"""
        questions = []
        
        question_blocks = re.split(r'(?=\d+[\.\)]\s)', text)
        
        for block in question_blocks:
            if not block.strip():
                continue
            
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            if len(lines) < 4:
                continue
            
            question_text = lines[0] if lines else ""
            options = []
            correct_answer = ""
            
            for line in lines[1:]:
                option_match = re.match(r'^([A-E])[\.\)]\s*(.+)$', line, re.IGNORECASE)
                if option_match:
                    options.append(option_match.group(2).strip())
                else:
                    answer_match = re.match(r'ANSWER:\s*(.+)$', line, re.IGNORECASE)
                    if answer_match:
                        correct_answer = answer_match.group(1).strip()
            
            if question_text and len(options) >= 2 and correct_answer:
                questions.append(Question(
                    question=question_text,
                    options=options,
                    correct_answer=correct_answer,
                    category=None
                ))
        
        return questions

