import os
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import json
import shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image
import logging

# Import face verification modules
from face.extract_id_face import extract_face
from face.infer_match import extract_features, cosine_similarity

class BatchProcessor:
    """Batch processing system for multiple face verifications"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config = self.load_config(config_file)
        self.setup_logging()
        self.results = []
        self.errors = []
        
    def setup_logging(self):
        """Setup logging for batch processing"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('batch_processing.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def load_config(self, config_file: str) -> Dict:
        """Load configuration settings"""
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
        
        # Default configuration
        return {
            "verification": {
                "threshold": 0.4,
                "max_workers": 4,
                "timeout": 30,
                "retry_attempts": 2
            },
            "output": {
                "save_images": True,
                "create_report": True,
                "export_formats": ["csv", "json", "excel"]
            }
        }
    
    def validate_input_files(self, selfie_files: List[str], id_card_files: List[str]) -> Tuple[bool, List[str]]:
        """Validate input files before processing"""
        errors = []
        
        # Check if files exist
        for file_path in selfie_files + id_card_files:
            if not os.path.exists(file_path):
                errors.append(f"File not found: {file_path}")
        
        # Check file extensions
        allowed_extensions = self.config.get("verification", {}).get("allowed_extensions", ["jpg", "jpeg", "png"])
        for file_path in selfie_files + id_card_files:
            ext = os.path.splitext(file_path)[1].lower().lstrip('.')
            if ext not in allowed_extensions:
                errors.append(f"Unsupported file extension: {file_path}")
        
        # Check file sizes
        max_size = self.config.get("verification", {}).get("max_file_size", 10) * 1024 * 1024  # Convert to bytes
        for file_path in selfie_files + id_card_files:
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                if file_size > max_size:
                    errors.append(f"File too large: {file_path} ({file_size / (1024*1024):.1f} MB)")
        
        return len(errors) == 0, errors
    
    def process_single_verification(self, selfie_path: str, id_card_path: str, 
                                  output_dir: str, threshold: float) -> Dict:
        """Process a single verification pair"""
        try:
            # Generate unique output paths
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            base_name = f"batch_{timestamp}"
            
            id_face_path = os.path.join(output_dir, f"{base_name}_idface.jpg")
            
            # Extract face from ID card
            face_extracted = extract_face(id_card_path, id_face_path)
            if not face_extracted:
                return {
                    'selfie_file': os.path.basename(selfie_path),
                    'id_card_file': os.path.basename(id_card_path),
                    'status': 'ERROR',
                    'error': 'Face not detected in ID card',
                    'similarity': 0.0,
                    'match': 'NO'
                }
            
            # Extract features
            feat_selfie = extract_features(selfie_path)
            feat_id = extract_features(id_face_path)
            
            # Calculate similarity
            similarity = cosine_similarity([feat_selfie], [feat_id])[0][0]
            
            # Determine match
            match = "YES" if similarity >= threshold else "NO"
            
            # Calculate confidence
            if similarity >= 0.8:
                confidence = "Very High"
            elif similarity >= 0.6:
                confidence = "High"
            elif similarity >= 0.4:
                confidence = "Medium"
            else:
                confidence = "Low"
            
            result = {
                'selfie_file': os.path.basename(selfie_path),
                'id_card_file': os.path.basename(id_card_path),
                'status': 'SUCCESS',
                'similarity': round(similarity, 4),
                'match': match,
                'confidence': confidence,
                'threshold': threshold,
                'processing_time': datetime.now().isoformat()
            }
            
            # Save processed images if configured
            if self.config.get("output", {}).get("save_images", True):
                self._save_processed_images(selfie_path, id_card_path, id_face_path, output_dir, base_name)
                result['processed_images'] = {
                    'selfie': f"{base_name}_selfie.jpg",
                    'id_card': f"{base_name}_idcard.jpg",
                    'id_face': f"{base_name}_idface.jpg"
                }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing {selfie_path} vs {id_card_path}: {str(e)}")
            return {
                'selfie_file': os.path.basename(selfie_path),
                'id_card_file': os.path.basename(id_card_path),
                'status': 'ERROR',
                'error': str(e),
                'similarity': 0.0,
                'match': 'NO'
            }
    
    def _save_processed_images(self, selfie_path: str, id_card_path: str, id_face_path: str, 
                              output_dir: str, base_name: str):
        """Save processed images to output directory"""
        try:
            # Copy selfie
            shutil.copy2(selfie_path, os.path.join(output_dir, f"{base_name}_selfie.jpg"))
            
            # Copy ID card
            shutil.copy2(id_card_path, os.path.join(output_dir, f"{base_name}_idcard.jpg"))
            
            # ID face is already saved during processing
        except Exception as e:
            self.logger.warning(f"Could not save processed images: {e}")
    
    def process_batch(self, selfie_files: List[str], id_card_files: List[str], 
                     output_dir: str = "batch_output") -> Dict:
        """Process batch of verifications"""
        start_time = datetime.now()
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Validate input files
        is_valid, errors = self.validate_input_files(selfie_files, id_card_files)
        if not is_valid:
            return {
                'status': 'ERROR',
                'errors': errors,
                'total_processed': 0,
                'successful': 0,
                'failed': 0
            }
        
        # Get configuration
        threshold = self.config.get("verification", {}).get("threshold", 0.4)
        max_workers = self.config.get("verification", {}).get("max_workers", 4)
        
        # Generate all combinations
        combinations = []
        for selfie_file in selfie_files:
            for id_card_file in id_card_files:
                combinations.append((selfie_file, id_card_file))
        
        total_combinations = len(combinations)
        self.logger.info(f"Starting batch processing of {total_combinations} combinations")
        
        # Process combinations
        results = []
        successful = 0
        failed = 0
        
        # Use ThreadPoolExecutor for parallel processing
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_combo = {
                executor.submit(self.process_single_verification, selfie, id_card, output_dir, threshold): (selfie, id_card)
                for selfie, id_card in combinations
            }
            
            # Process completed tasks
            for future in as_completed(future_to_combo):
                result = future.result()
                results.append(result)
                
                if result['status'] == 'SUCCESS':
                    successful += 1
                else:
                    failed += 1
                
                # Log progress
                processed = len(results)
                if processed % 10 == 0 or processed == total_combinations:
                    self.logger.info(f"Processed {processed}/{total_combinations} combinations")
        
        # Calculate summary statistics
        end_time = datetime.now()
        processing_duration = (end_time - start_time).total_seconds()
        
        if results:
            similarities = [r['similarity'] for r in results if r['status'] == 'SUCCESS']
            avg_similarity = np.mean(similarities) if similarities else 0
            min_similarity = np.min(similarities) if similarities else 0
            max_similarity = np.max(similarities) if similarities else 0
        else:
            avg_similarity = min_similarity = max_similarity = 0
        
        summary = {
            'status': 'COMPLETED',
            'total_combinations': total_combinations,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / total_combinations * 100) if total_combinations > 0 else 0,
            'processing_duration_seconds': processing_duration,
            'avg_similarity': round(avg_similarity, 4),
            'min_similarity': round(min_similarity, 4),
            'max_similarity': round(max_similarity, 4),
            'threshold': threshold,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat()
        }
        
        # Save results
        self.results = results
        self._save_batch_results(results, summary, output_dir)
        
        # Generate report if configured
        if self.config.get("output", {}).get("create_report", True):
            self._generate_batch_report(results, summary, output_dir)
        
        self.logger.info(f"Batch processing completed. {successful} successful, {failed} failed")
        
        return {
            'summary': summary,
            'results': results,
            'output_directory': output_dir
        }
    
    def _save_batch_results(self, results: List[Dict], summary: Dict, output_dir: str):
        """Save batch processing results"""
        # Save detailed results
        results_df = pd.DataFrame(results)
        results_file = os.path.join(output_dir, "batch_results.csv")
        results_df.to_csv(results_file, index=False)
        
        # Save summary
        summary_file = os.path.join(output_dir, "batch_summary.json")
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        self.logger.info(f"Results saved to {output_dir}")
    
    def _generate_batch_report(self, results: List[Dict], summary: Dict, output_dir: str):
        """Generate comprehensive batch processing report"""
        try:
            # Create report HTML
            report_html = self._create_html_report(results, summary)
            report_file = os.path.join(output_dir, "batch_report.html")
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_html)
            
            # Create Excel report with multiple sheets
            excel_file = os.path.join(output_dir, "batch_report.xlsx")
            self._create_excel_report(results, summary, excel_file)
            
            self.logger.info(f"Reports generated: {report_file}, {excel_file}")
            
        except Exception as e:
            self.logger.error(f"Error generating report: {e}")
    
    def _create_html_report(self, results: List[Dict], summary: Dict) -> str:
        """Create HTML report for batch processing results"""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Batch Processing Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .summary {{ background-color: #e8f4f8; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                .results {{ margin: 20px 0; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .success {{ color: green; }}
                .error {{ color: red; }}
                .warning {{ color: orange; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🔍 Batch Face Verification Report</h1>
                <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <div class="summary">
                <h2>📊 Summary</h2>
                <p><strong>Total Combinations:</strong> {summary['total_combinations']}</p>
                <p><strong>Successful:</strong> {summary['successful']}</p>
                <p><strong>Failed:</strong> {summary['failed']}</p>
                <p><strong>Success Rate:</strong> {summary['success_rate']:.1f}%</p>
                <p><strong>Processing Duration:</strong> {summary['processing_duration_seconds']:.1f} seconds</p>
                <p><strong>Threshold:</strong> {summary['threshold']}</p>
                <p><strong>Average Similarity:</strong> {summary['avg_similarity']}</p>
            </div>
            
            <div class="results">
                <h2>📋 Detailed Results</h2>
                <table>
                    <tr>
                        <th>Selfie File</th>
                        <th>ID Card File</th>
                        <th>Status</th>
                        <th>Similarity</th>
                        <th>Match</th>
                        <th>Confidence</th>
                    </tr>
        """
        
        for result in results:
            status_class = "success" if result['status'] == 'SUCCESS' else "error"
            html_content += f"""
                    <tr>
                        <td>{result['selfie_file']}</td>
                        <td>{result['id_card_file']}</td>
                        <td class="{status_class}">{result['status']}</td>
                        <td>{result.get('similarity', 'N/A')}</td>
                        <td>{result.get('match', 'N/A')}</td>
                        <td>{result.get('confidence', 'N/A')}</td>
                    </tr>
            """
        
        html_content += """
                </table>
            </div>
        </body>
        </html>
        """
        
        return html_content
    
    def _create_excel_report(self, results: List[Dict], summary: Dict, excel_file: str):
        """Create Excel report with multiple sheets"""
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            # Summary sheet
            summary_df = pd.DataFrame([summary])
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Results sheet
            results_df = pd.DataFrame(results)
            results_df.to_excel(writer, sheet_name='Results', index=False)
            
            # Statistics sheet
            if results:
                successful_results = [r for r in results if r['status'] == 'SUCCESS']
                if successful_results:
                    similarities = [r['similarity'] for r in successful_results]
                    stats_data = {
                        'Metric': ['Count', 'Mean', 'Std', 'Min', '25%', '50%', '75%', 'Max'],
                        'Similarity': [
                            len(similarities),
                            np.mean(similarities),
                            np.std(similarities),
                            np.min(similarities),
                            np.percentile(similarities, 25),
                            np.percentile(similarities, 50),
                            np.percentile(similarities, 75),
                            np.max(similarities)
                        ]
                    }
                    stats_df = pd.DataFrame(stats_data)
                    stats_df.to_excel(writer, sheet_name='Statistics', index=False)
    
    def get_processing_status(self) -> Dict:
        """Get current processing status"""
        return {
            'total_results': len(self.results),
            'total_errors': len(self.errors),
            'last_update': datetime.now().isoformat()
        }
    
    def export_results(self, format: str = "csv", output_dir: str = None) -> str:
        """Export results in specified format"""
        if not self.results:
            raise ValueError("No results to export. Run batch processing first.")
        
        if output_dir is None:
            output_dir = "batch_output"
        
        os.makedirs(output_dir, exist_ok=True)
        
        if format.lower() == "csv":
            filename = os.path.join(output_dir, f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
            df = pd.DataFrame(self.results)
            df.to_csv(filename, index=False)
            return filename
        
        elif format.lower() == "json":
            filename = os.path.join(output_dir, f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
            with open(filename, 'w') as f:
                json.dump(self.results, f, indent=2, default=str)
            return filename
        
        elif format.lower() == "excel":
            filename = os.path.join(output_dir, f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
            df = pd.DataFrame(self.results)
            df.to_excel(filename, index=False)
            return filename
        
        else:
            raise ValueError(f"Unsupported format: {format}")

# Example usage
if __name__ == "__main__":
    # Initialize batch processor
    processor = BatchProcessor()
    
    # Example file paths (replace with actual paths)
    selfie_files = [
        "path/to/selfie1.jpg",
        "path/to/selfie2.jpg"
    ]
    
    id_card_files = [
        "path/to/idcard1.jpg",
        "path/to/idcard2.jpg"
    ]
    
    # Process batch
    try:
        result = processor.process_batch(selfie_files, id_card_files)
        print("Batch processing completed!")
        print(f"Summary: {result['summary']}")
        
        # Export results
        csv_file = processor.export_results("csv")
        print(f"Results exported to: {csv_file}")
        
    except Exception as e:
        print(f"Error during batch processing: {e}")
