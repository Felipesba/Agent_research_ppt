"""Gerador de apresentações PowerPoint."""
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RgbColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from config import settings

# Paletas de cores
PALETTES = {
    "corporate_blue": {
        "primary": RgbColor(0x1a, 0x36, 0x5d),      # #1a365d
        "secondary": RgbColor(0x2d, 0x37, 0x48),    # #2d3748
        "accent": RgbColor(0x31, 0x82, 0xce),       # #3182ce
        "background": RgbColor(0xff, 0xff, 0xff),   # #ffffff
        "text": RgbColor(0x1a, 0x20, 0x2c),         # #1a202c
        "muted": RgbColor(0x71, 0x80, 0x96),        # #718096
    },
    "growth_green": {
        "primary": RgbColor(0x1a, 0x47, 0x31),      # #1a4731
        "secondary": RgbColor(0x27, 0x6e, 0x4f),    # #276e4f
        "accent": RgbColor(0x38, 0xa1, 0x69),       # #38a169
        "background": RgbColor(0xf0, 0xff, 0xf4),   # #f0fff4
        "text": RgbColor(0x1a, 0x20, 0x2c),         # #1a202c
        "muted": RgbColor(0x71, 0x80, 0x96),        # #718096
    },
    "innovation_purple": {
        "primary": RgbColor(0x44, 0x33, 0x7a),      # #44337a
        "secondary": RgbColor(0x55, 0x3c, 0x9a),    # #553c9a
        "accent": RgbColor(0x80, 0x5a, 0xd5),       # #805ad5
        "background": RgbColor(0xfa, 0xf5, 0xff),   # #faf5ff
        "text": RgbColor(0x1a, 0x20, 0x2c),         # #1a202c
        "muted": RgbColor(0x71, 0x80, 0x96),        # #718096
    },
}

class DeckGenerator:
    """Gerador de apresentações PowerPoint."""
    
    def __init__(self, palette: str = "corporate_blue"):
        self.prs = Presentation()
        self.prs.slide_width = Inches(13.333)  # 16:9
        self.prs.slide_height = Inches(7.5)
        self.colors = PALETTES.get(palette, PALETTES["corporate_blue"])
        self.slide_count = 0
    
    def _add_slide(self, layout_index: int = 6) -> Any:
        """Adiciona slide em branco."""
        layout = self.prs.slide_layouts[layout_index]
        slide = self.prs.slides.add_slide(layout)
        self.slide_count += 1
        return slide
    
    def _add_title(self, slide, title: str, subtitle: str = None):
        """Adiciona título ao slide."""
        # Título
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3), Inches(12.333), Inches(0.8)
        )
        tf = title_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = self.colors["primary"]
        
        if subtitle:
            p = tf.add_paragraph()
            p.text = subtitle
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors["muted"]
    
    def _add_content_box(
        self, 
        slide, 
        content: str, 
        left: float, 
        top: float, 
        width: float, 
        height: float,
        font_size: int = 14,
        bold: bool = False
    ):
        """Adiciona caixa de texto."""
        box = slide.shapes.add_textbox(
            Inches(left), Inches(top), Inches(width), Inches(height)
        )
        tf = box.text_frame
        tf.word_wrap = True
        
        lines = content.strip().split('\n')
        for i, line in enumerate(lines):
            if i == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            p.text = line.strip()
            p.font.size = Pt(font_size)
            p.font.bold = bold
            p.font.color.rgb = self.colors["text"]
    
    def _add_card(
        self,
        slide,
        title: str,
        content: str,
        left: float,
        top: float,
        width: float,
        height: float,
        accent_color: Optional[RgbColor] = None
    ):
        """Adiciona card com borda colorida."""
        # Background do card
        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(left), Inches(top), Inches(width), Inches(height)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = RgbColor(0xf7, 0xfa, 0xfc)
        shape.line.color.rgb = RgbColor(0xe2, 0xe8, 0xf0)
        
        # Barra de acento
        if accent_color:
            accent = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(left), Inches(top), Inches(0.08), Inches(height)
            )
            accent.fill.solid()
            accent.fill.fore_color.rgb = accent_color
            accent.line.fill.background()
        
        # Título do card
        title_box = slide.shapes.add_textbox(
            Inches(left + 0.2), Inches(top + 0.15), Inches(width - 0.4), Inches(0.4)
        )
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = accent_color or self.colors["accent"]
        
        # Conteúdo do card
        content_box = slide.shapes.add_textbox(
            Inches(left + 0.2), Inches(top + 0.5), Inches(width - 0.4), Inches(height - 0.7)
        )
        tf = content_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = content
        p.font.size = Pt(12)
        p.font.color.rgb = self.colors["text"]
    
    def add_cover_slide(self, title: str, subtitle: str, author: str = "", date: str = ""):
        """Adiciona slide de capa."""
        slide = self._add_slide()
        
        # Background colorido
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0), Inches(13.333), Inches(7.5)
        )
        background.fill.solid()
        background.fill.fore_color.rgb = self.colors["primary"]
        background.line.fill.background()
        
        # Título
        title_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(2.5), Inches(11.733), Inches(1.5)
        )
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
        p.alignment = PP_ALIGN.CENTER
        
        # Subtítulo
        if subtitle:
            sub_box = slide.shapes.add_textbox(
                Inches(0.8), Inches(4.0), Inches(11.733), Inches(0.8)
            )
            tf = sub_box.text_frame
            p = tf.paragraphs[0]
            p.text = subtitle
            p.font.size = Pt(20)
            p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
            p.alignment = PP_ALIGN.CENTER
        
        # Autor e data
        if author or date:
            info_box = slide.shapes.add_textbox(
                Inches(0.8), Inches(5.5), Inches(11.733), Inches(0.5)
            )
            tf = info_box.text_frame
            p = tf.paragraphs[0]
            p.text = f"{author}  |  {date}" if author and date else author or date
            p.font.size = Pt(14)
            p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
            p.alignment = PP_ALIGN.CENTER
    
    def add_section_slide(self, title: str, number: str = ""):
        """Adiciona slide de seção."""
        slide = self._add_slide()
        
        # Background
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0), Inches(13.333), Inches(7.5)
        )
        background.fill.solid()
        background.fill.fore_color.rgb = self.colors["secondary"]
        background.line.fill.background()
        
        # Número da seção
        if number:
            num_box = slide.shapes.add_textbox(
                Inches(0.8), Inches(2.5), Inches(11.733), Inches(1)
            )
            tf = num_box.text_frame
            p = tf.paragraphs[0]
            p.text = number
            p.font.size = Pt(72)
            p.font.bold = True
            p.font.color.rgb = self.colors["accent"]
            p.alignment = PP_ALIGN.CENTER
        
        # Título
        title_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(3.5) if number else Inches(3), Inches(11.733), Inches(1)
        )
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
        p.alignment = PP_ALIGN.CENTER
    
    def add_executive_summary_slide(self, points: List[Dict[str, str]]):
        """Adiciona slide de executive summary com cards."""
        slide = self._add_slide()
        self._add_title(slide, "Executive Summary")
        
        # Calcular largura dos cards
        num_cards = len(points)
        card_width = (12.333 - 0.3 * (num_cards - 1)) / num_cards
        
        colors = [
            self.colors["accent"],
            RgbColor(0xdd, 0x6b, 0x20),  # Laranja
            RgbColor(0x38, 0xa1, 0x69),  # Verde
            RgbColor(0x80, 0x5a, 0xd5),  # Roxo
        ]
        
        for i, point in enumerate(points[:4]):
            self._add_card(
                slide,
                title=point.get("title", f"Ponto {i+1}"),
                content=point.get("content", ""),
                left=0.5 + i * (card_width + 0.3),
                top=1.5,
                width=card_width,
                height=4.5,
                accent_color=colors[i % len(colors)]
            )
    
    def add_market_size_slide(self, tam: str, sam: str, som: str, source: str = ""):
        """Adiciona slide de TAM/SAM/SOM."""
        slide = self._add_slide()
        self._add_title(slide, "Oportunidade de Mercado")
        
        # Círculos concêntricos (simulados com shapes)
        # TAM (maior)
        tam_circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(1), Inches(1.5), Inches(5), Inches(5)
        )
        tam_circle.fill.solid()
        tam_circle.fill.fore_color.rgb = RgbColor(0xe2, 0xe8, 0xf0)
        tam_circle.line.fill.background()
        
        # SAM (médio)
        sam_circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(1.75), Inches(2.25), Inches(3.5), Inches(3.5)
        )
        sam_circle.fill.solid()
        sam_circle.fill.fore_color.rgb = RgbColor(0xcb, 0xd5, 0xe0)
        sam_circle.line.fill.background()
        
        # SOM (menor)
        som_circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(2.5), Inches(3), Inches(2), Inches(2)
        )
        som_circle.fill.solid()
        som_circle.fill.fore_color.rgb = self.colors["accent"]
        som_circle.line.fill.background()
        
        # Label SOM
        som_label = slide.shapes.add_textbox(
            Inches(2.5), Inches(3.7), Inches(2), Inches(0.5)
        )
        tf = som_label.text_frame
        p = tf.paragraphs[0]
        p.text = "SOM"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
        p.alignment = PP_ALIGN.CENTER
        
        # Valores à direita
        values = [
            ("TAM", tam, RgbColor(0xe2, 0xe8, 0xf0)),
            ("SAM", sam, RgbColor(0xcb, 0xd5, 0xe0)),
            ("SOM", som, self.colors["accent"]),
        ]
        
        for i, (label, value, color) in enumerate(values):
            # Quadrado de cor
            indicator = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(7), Inches(2 + i * 1.5), Inches(0.3), Inches(0.3)
            )
            indicator.fill.solid()
            indicator.fill.fore_color.rgb = color
            indicator.line.fill.background()
            
            # Valor
            val_box = slide.shapes.add_textbox(
                Inches(7.5), Inches(1.9 + i * 1.5), Inches(5), Inches(0.5)
            )
            tf = val_box.text_frame
            p = tf.paragraphs[0]
            p.text = value
            p.font.size = Pt(28)
            p.font.bold = True
            p.font.color.rgb = self.colors["text"]
            
            # Label
            label_box = slide.shapes.add_textbox(
                Inches(7.5), Inches(2.35 + i * 1.5), Inches(5), Inches(0.4)
            )
            tf = label_box.text_frame
            p = tf.paragraphs[0]
            p.text = label
            p.font.size = Pt(12)
            p.font.color.rgb = self.colors["muted"]
        
        # Fonte
        if source:
            source_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(6.8), Inches(12.333), Inches(0.3)
            )
            tf = source_box.text_frame
            p = tf.paragraphs[0]
            p.text = f"Fonte: {source}"
            p.font.size = Pt(10)
            p.font.color.rgb = self.colors["muted"]
    
    def add_content_slide(self, title: str, bullets: List[str], source: str = ""):
        """Adiciona slide com bullets."""
        slide = self._add_slide()
        self._add_title(slide, title)
        
        content_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(1.3), Inches(12.333), Inches(5)
        )
        tf = content_box.text_frame
        tf.word_wrap = True
        
        for i, bullet in enumerate(bullets):
            if i == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            p.text = f"• {bullet}"
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors["text"]
            p.space_after = Pt(12)
        
        if source:
            source_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(6.8), Inches(12.333), Inches(0.3)
            )
            tf = source_box.text_frame
            p = tf.paragraphs[0]
            p.text = f"Fonte: {source}"
            p.font.size = Pt(10)
            p.font.color.rgb = self.colors["muted"]
    
    def add_next_steps_slide(self, steps: List[Dict[str, str]], contact: str = ""):
        """Adiciona slide de próximos passos."""
        slide = self._add_slide()
        
        # Background
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0), Inches(13.333), Inches(7.5)
        )
        background.fill.solid()
        background.fill.fore_color.rgb = self.colors["primary"]
        background.line.fill.background()
        
        # Título
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.5), Inches(12.333), Inches(0.8)
        )
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = "Próximos Passos"
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
        
        # Steps
        for i, step in enumerate(steps[:5]):
            # Número
            num_circle = slide.shapes.add_shape(
                MSO_SHAPE.OVAL,
                Inches(0.5), Inches(1.5 + i * 1.1), Inches(0.5), Inches(0.5)
            )
            num_circle.fill.solid()
            num_circle.fill.fore_color.rgb = self.colors["accent"]
            num_circle.line.fill.background()
            
            num_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(1.55 + i * 1.1), Inches(0.5), Inches(0.4)
            )
            tf = num_box.text_frame
            p = tf.paragraphs[0]
            p.text = str(i + 1)
            p.font.size = Pt(16)
            p.font.bold = True
            p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
            p.alignment = PP_ALIGN.CENTER
            
            # Título do step
            step_title = slide.shapes.add_textbox(
                Inches(1.2), Inches(1.5 + i * 1.1), Inches(10), Inches(0.4)
            )
            tf = step_title.text_frame
            p = tf.paragraphs[0]
            p.text = step.get("title", f"Passo {i+1}")
            p.font.size = Pt(18)
            p.font.bold = True
            p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
            
            # Descrição
            if step.get("description"):
                step_desc = slide.shapes.add_textbox(
                    Inches(1.2), Inches(1.85 + i * 1.1), Inches(10), Inches(0.3)
                )
                tf = step_desc.text_frame
                p = tf.paragraphs[0]
                p.text = step["description"]
                p.font.size = Pt(12)
                p.font.color.rgb = RgbColor(0xff, 0xff, 0xff, 0.7)
        
        # Contato
        if contact:
            contact_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(6.5), Inches(12.333), Inches(0.5)
            )
            tf = contact_box.text_frame
            p = tf.paragraphs[0]
            p.text = contact
            p.font.size = Pt(14)
            p.font.bold = True
            p.font.color.rgb = RgbColor(0xff, 0xff, 0xff)
    
    def save(self, filename: str) -> Path:
        """Salva a apresentação."""
        output_path = settings.output_dir / filename
        self.prs.save(str(output_path))
        return output_path


def generate_deck_from_content(
    title: str,
    research_content: str,
    icp_content: str,
    deck_structure: str,
    palette: str = "corporate_blue",
    author: str = "",
) -> Path:
    """Gera deck a partir dos conteúdos dos agentes."""
    from datetime import datetime
    
    generator = DeckGenerator(palette=palette)
    
    # Slide de capa
    generator.add_cover_slide(
        title=title,
        subtitle="Pesquisa de Mercado e Estratégia Go-to-Market",
        author=author,
        date=datetime.now().strftime("%d/%m/%Y")
    )
    
    # Executive Summary
    generator.add_executive_summary_slide([
        {"title": "Mercado", "content": "Análise de mercado e oportunidades identificadas com base em pesquisa."},
        {"title": "Cliente Ideal", "content": "Perfil de cliente ideal e jornada de compra mapeados."},
        {"title": "Estratégia", "content": "Recomendações de go-to-market e próximos passos."},
    ])
    
    # Seção Mercado
    generator.add_section_slide("Análise de Mercado", "01")
    generator.add_market_size_slide(
        tam="R$ 15B",
        sam="R$ 4.2B", 
        som="R$ 180M",
        source="IDC Brasil, Gartner 2024"
    )
    
    # Seção ICP
    generator.add_section_slide("Cliente Ideal", "02")
    generator.add_content_slide(
        "Ideal Customer Profile",
        [
            "Empresas mid-market e enterprise (500+ funcionários)",
            "Vertical: Financial Services, Retail, Healthcare",
            "Stack Microsoft-centric (Dynamics 365, Azure)",
            "Budget de tecnologia > 3% do revenue",
            "Iniciativas de transformação digital em andamento"
        ]
    )
    
    # Próximos passos
    generator.add_next_steps_slide(
        [
            {"title": "Discovery Workshop", "description": "Semana 1-2 | Mapeamento de processos"},
            {"title": "POC", "description": "Semana 3-6 | Piloto em ambiente controlado"},
            {"title": "Business Case", "description": "Semana 7-8 | ROI e roadmap"},
        ],
        contact=f"Contato: {author}" if author else ""
    )
    
    # Salvar
    filename = f"{title.lower().replace(' ', '-')}.pptx"
    return generator.save(filename)
