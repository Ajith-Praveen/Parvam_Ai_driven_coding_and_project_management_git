"""
Text Analyzer using TextBlob
Requirements: pip install textblob
             python -m textblob.download_corpora
             pip install reportlab
"""

from textblob import TextBlob
from collections import Counter
import re
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import os
from datetime import datetime


def analyze_text(text: str) -> dict:
    blob = TextBlob(text)

    # --- Tokenization ---
    word_tokens = blob.words
    sentence_tokens = blob.sentences

    # --- POS Tagging ---
    pos_tags = blob.tags

    # --- Noun Phrases ---
    noun_phrases = list(blob.noun_phrases)

    # --- Sentiment Analysis ---
    sentiment = blob.sentiment  # .polarity (-1 to 1), .subjectivity (0 to 1)

    # --- Word Frequency ---
    word_freq = Counter(word.lower() for word in word_tokens if word.isalpha())
    top_words = word_freq.most_common(10)

    # --- Basic Stats ---
    unique_words = set(w.lower() for w in word_tokens if w.isalpha())
    avg_word_len = (
        round(sum(len(w) for w in word_tokens if w.isalpha()) / len(word_tokens), 2)
        if word_tokens
        else 0
    )
    avg_sentence_len = (
        round(len(word_tokens) / len(sentence_tokens), 2) if sentence_tokens else 0
    )

    # --- Spelling Correction ---
    corrected = str(blob.correct())

    return {
        "stats": {
            "total_words": len(word_tokens),
            "unique_words": len(unique_words),
            "sentences": len(sentence_tokens),
            "characters": len(text),
            "avg_word_length": avg_word_len,
            "avg_sentence_length": avg_sentence_len,
        },
        "tokens": {
            "word_tokens": list(word_tokens),
            "sentence_tokens": [str(s) for s in sentence_tokens],
        },
        "pos_tags": pos_tags,
        "noun_phrases": noun_phrases,
        "sentiment": {
            "polarity": round(sentiment.polarity, 4),
            "subjectivity": round(sentiment.subjectivity, 4),
            "label": (
                "Positive"
                if sentiment.polarity > 0.1
                else "Negative" if sentiment.polarity < -0.1 else "Neutral"
            ),
        },
        "top_words": top_words,
        "corrected_text": corrected,
    }


def print_report(result: dict) -> None:
    sep = "-" * 60

    print("\n" + "=" * 60)
    print("           TEXT ANALYSIS REPORT (TextBlob)")
    print("=" * 60)

    # Stats
    s = result["stats"]
    print("\n📊 STATISTICS")
    print(sep)
    print(f"  Total words       : {s['total_words']}")
    print(f"  Unique words      : {s['unique_words']}")
    print(f"  Sentences         : {s['sentences']}")
    print(f"  Characters        : {s['characters']}")
    print(f"  Avg word length   : {s['avg_word_length']} chars")
    print(f"  Avg sentence len  : {s['avg_sentence_length']} words")

    # Sentiment
    sent = result["sentiment"]
    print("\n💬 SENTIMENT ANALYSIS")
    print(sep)
    print(f"  Label       : {sent['label']}")
    print(f"  Polarity    : {sent['polarity']}  (-1=negative, +1=positive)")
    print(f"  Subjectivity: {sent['subjectivity']}  (0=objective, 1=subjective)")

    # Tokens
    print("\n🔤 WORD TOKENS (first 20)")
    print(sep)
    print(" ", list(result["tokens"]["word_tokens"])[:20])

    print("\n📝 SENTENCE TOKENS")
    print(sep)
    for i, s in enumerate(result["tokens"]["sentence_tokens"], 1):
        print(f"  [{i}] {s}")

    # POS Tags
    print("\n🏷️  POS TAGS (first 20)")
    print(sep)
    for word, tag in result["pos_tags"][:20]:
        tag_name = POS_LEGEND.get(tag, "Unknown")
        print(f"  {word:<20} → {tag} ({tag_name})")

    # Noun Phrases
    print("\n🔍 NOUN PHRASES")
    print(sep)
    if result["noun_phrases"]:
        print(" ", result["noun_phrases"])
    else:
        print("  (none detected)")

    # Top Words
    print("\n📈 TOP 10 MOST FREQUENT WORDS")
    print(sep)
    for word, count in result["top_words"]:
        bar = "█" * count
        print(f"  {word:<20} {count:>3}  {bar}")

    # Spelling
    print("\n✏️  SPELL-CORRECTED TEXT")
    print(sep)
    print(f"  {result['corrected_text']}")

    print("\n" + "=" * 60 + "\n")


# ── POS tag reference ──────────────────────────────────────────
POS_LEGEND = {
    "CC": "Coordinating conjunction",
    "CD": "Cardinal number",
    "DT": "Determiner",
    "EX": "Existential 'there'",
    "FW": "Foreign word",
    "IN": "Preposition / subordinating conjunction",
    "JJ": "Adjective",
    "JJR": "Adjective, comparative",
    "JJS": "Adjective, superlative",
    "LS": "List item marker",
    "MD": "Modal",
    "NN": "Noun, singular or mass",
    "NNS": "Noun, plural",
    "NNP": "Proper noun, singular",
    "NNPS": "Proper noun, plural",
    "PDT": "Predeterminer",
    "POS": "Possessive ending",
    "PRP": "Personal pronoun",
    "PRP$": "Possessive pronoun",
    "RB": "Adverb",
    "RBR": "Adverb, comparative",
    "RBS": "Adverb, superlative",
    "RP": "Particle",
    "TO": "to",
    "UH": "Interjection",
    "VB": "Verb, base form",
    "VBD": "Verb, past tense",
    "VBG": "Verb, gerund",
    "VBN": "Verb, past participle",
    "VBP": "Verb, non-3rd person singular present",
    "VBZ": "Verb, 3rd person singular present",
    "WDT": "Wh-determiner",
    "WP": "Wh-pronoun",
    "WP$": "Possessive wh-pronoun",
    "WRB": "Wh-adverb",
}


# ── PDF Generation ─────────────────────────────────────────────
def generate_pdf_report(result: dict, text: str, output_path: str = "analyzed_texts") -> str:
    """Generate a PDF report of the text analysis."""
    
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(output_path, f"text_analysis_{timestamp}.pdf")
    
    # Create PDF document
    doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=12,
        alignment=1  # Center
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#2e5c8a'),
        spaceAfter=8,
        spaceBefore=8
    )
    
    # Title
    story.append(Paragraph("TEXT ANALYSIS REPORT", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Input Text
    story.append(Paragraph("📝 Input Text:", heading_style))
    text_para = Paragraph(f"<font size=9>{text}</font>", styles['Normal'])
    story.append(text_para)
    story.append(Spacer(1, 0.15*inch))
    
    # Statistics section
    story.append(Paragraph("📊 Statistics:", heading_style))
    s = result["stats"]
    stats_data = [
        ["Metric", "Value"],
        ["Total Words", str(s['total_words'])],
        ["Unique Words", str(s['unique_words'])],
        ["Sentences", str(s['sentences'])],
        ["Characters", str(s['characters'])],
        ["Avg Word Length", f"{s['avg_word_length']} chars"],
        ["Avg Sentence Length", f"{s['avg_sentence_length']} words"],
    ]
    stats_table = Table(stats_data, colWidths=[2.5*inch, 2*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2e5c8a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    story.append(stats_table)
    story.append(Spacer(1, 0.15*inch))
    
    # Sentiment Analysis
    story.append(Paragraph("💬 Sentiment Analysis:", heading_style))
    sent = result["sentiment"]
    sentiment_data = [
        ["Metric", "Value"],
        ["Label", sent['label']],
        ["Polarity", f"{sent['polarity']} (-1=negative, +1=positive)"],
        ["Subjectivity", f"{sent['subjectivity']} (0=objective, 1=subjective)"],
    ]
    sentiment_table = Table(sentiment_data, colWidths=[2.5*inch, 2*inch])
    sentiment_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2e5c8a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    story.append(sentiment_table)
    story.append(Spacer(1, 0.15*inch))
    
    # Top 10 Words
    story.append(Paragraph("📈 Top 10 Most Frequent Words:", heading_style))
    top_words_data = [["Word", "Count"]]
    for word, count in result["top_words"]:
        top_words_data.append([word, str(count)])
    
    top_words_table = Table(top_words_data, colWidths=[2.5*inch, 2*inch])
    top_words_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2e5c8a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    story.append(top_words_table)
    story.append(Spacer(1, 0.15*inch))
    
    # Noun Phrases
    story.append(Paragraph("🔍 Noun Phrases:", heading_style))
    if result["noun_phrases"]:
        noun_text = ", ".join(result["noun_phrases"])
        story.append(Paragraph(f"<font size=9>{noun_text}</font>", styles['Normal']))
    else:
        story.append(Paragraph("<font size=9>(none detected)</font>", styles['Normal']))
    story.append(Spacer(1, 0.15*inch))
    
    # POS Tags
    story.append(Paragraph("🏷️  POS Tags (first 20):", heading_style))
    pos_data = [["Word", "Tag", "Description"]]
    for word, tag in result["pos_tags"][:20]:
        tag_name = POS_LEGEND.get(tag, "Unknown")
        pos_data.append([word, tag, tag_name])
    
    pos_table = Table(pos_data, colWidths=[1.5*inch, 0.8*inch, 2.2*inch])
    pos_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2e5c8a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(pos_table)
    story.append(Spacer(1, 0.15*inch))
    
    # Corrected Text
    story.append(Paragraph("✏️  Spell-Corrected Text:", heading_style))
    corrected_para = Paragraph(f"<font size=9>{result['corrected_text']}</font>", styles['Normal'])
    story.append(corrected_para)
    
    # Build PDF
    doc.build(story)
    
    return filename



if __name__ == "__main__":
    sample_text = (
        "Natural language processing is a fascinating field of artificial intelligence. "
        "TextBlob makes it incredibly easy to perform text analysis tasks in Python. "
        "It provides a simple API for common NLP operations such as tokenization, "
        "part-of-speech tagging, noun phrase extraction, and sentiment analysis. "
        "Developers absolutly love using TextBlob becuase it is intuitive and powerful."
    )

    print("Input text:")
    print(f'  "{sample_text}"\n')

    result = analyze_text(sample_text)
    print_report(result)
    
    # Generate PDF report
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_folder = os.path.join(script_dir, "analyzed_texts")
    pdf_file = generate_pdf_report(result, sample_text, output_folder)
    
    print(f"\n✅ PDF report saved to: {pdf_file}")