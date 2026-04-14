import os
import fitz  # PyMuPDF

def convert_pdfs_to_text():
    pdf_folder = "raw_pdfs"
    txt_folder = "guidelines_data"
    
    # Ensure the output folder exists
    os.makedirs(txt_folder, exist_ok=True)
    
    # Loop through all files in the raw_pdfs folder
    for filename in os.listdir(pdf_folder):
        if filename.endswith(".pdf"):
            pdf_path = os.path.join(pdf_folder, filename)
            
            # Change the extension from .pdf to .txt for the output file
            txt_filename = filename.replace(".pdf", ".txt")
            txt_path = os.path.join(txt_folder, txt_filename)
            
            print(f"Extracting text from: {filename}...")
            
            # Open the PDF and extract text from each page
            extracted_text = ""
            with fitz.open(pdf_path) as doc:
                for page_num in range(len(doc)):
                    page = doc.load_page(page_num)
                    extracted_text += page.get_text("text") + "\n\n"
            
            # Save the extracted text to the guidelines_data folder
            with open(txt_path, "w", encoding="utf-8") as txt_file:
                txt_file.write(extracted_text)
                
            print(f"Successfully saved to: {txt_path}\n")

if __name__ == "__main__":
    convert_pdfs_to_text()