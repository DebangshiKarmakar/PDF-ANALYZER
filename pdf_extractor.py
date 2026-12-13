import os
import json
import fitz
class PDFExtractor:
    #pdf page extractor and visualiser
    def __init__(self, output_base_dir: str="extracted_data", dpi:int=150):
        self.output_base_dir=output_base_dir
        self.dpi=dpi
        os.makedirs(self.output_base_dir, exist_ok=True)
    def extract(self, pdf_path:str) -> dict:
        if not os.path.exist(pdf_path):
            raise FileNotFoundError(f"PDF not found at: {pdf_path}")\
        #subfolder for this PDF
        pdf_name=os.path.splitext(os.path.basename(pdf_path))[0]
        doc_dir=os.path.join(self.output_base_dir, pdf_name)
        images_dir=os.path.join(doc_dir,"pages")
        os.makedirs(images_dir, exist_ok=True)
        doc= fitz.open(pdf_path)
        extracted_pages=[]
        for page_index in range(len(doc)):
            page=doc[page_index]
            page_num=page_index+1
            #plain text extraction
            raw_text = page.get_text("text").strip()
            #table extraction
            tables_markdown=[]
            try:
                found_tables=page.find_tables()
                for idx, table in enumerate(found_tables.tables):
                    tables_markdown.append({
                "table_index":idx+1, "markdown":table.to_markdown()
                })
            except Exception as e:
                print(f"[Warning] Table extraction skipped on oage {page_num}: {e}")
            #full page for png
            pix=page.get_pixmap(dpi=self.dpi)
            image_filename=f"page_{page_num:03d}.png"
            image_path= os.path.join(images_dir, image_filename)
            pix.save(image_path)
            #to verify if page has embedded image
            has_embedded_image=len(page.get_images(full=True))>0
            has_vector_drawing=len(page.get_drawings())>10
            page_record={
                "page_num":page_num,
                "text":raw_text,
                "tables": tables_markdown,
                "image_path": image_path,
                "has_visiual_elements": has_embedded_image or has_vector_drawing
            }
            extracted_pages.append(page_record)
    doc.close()
    #save
    manifest= {
        "source_pdf": os.path.abspath(pdf_path),
        "pdf_name": pdf_name,
        "total_pages":len(extracted_pages),
        "pages": extracted_pages
    }
    manifest_path=os.path.join(doc_dir,"manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest,f,indent=2, ensure_ascii=False)
    print(f"extraction complete: {len(extracted_page)} oages saved to '{doc_dir}'")
    return manifest
