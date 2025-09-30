#!/usr/bin/env python3
"""
Script to generate complete JSON structure for ALL Quran words
Format: {chapter_number: {verse_number: {word_number: cloud_url}}}
Generates from 001_001_001 to 114_006_003 based on quran_data.json
"""

import json
import os

def load_quran_data():
    """Load quran_data.json to get verse word counts"""
    with open('data/quran_data.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def generate_cloud_url(surah_num, verse_num, word_num, bucket_name="islamnow"):
    """Generate Google Cloud Storage URL for file"""
    filename = f"quran/word-by-word/{surah_num:03d}_{verse_num:03d}_{word_num:03d}.mp3"
    return f"https://storage.googleapis.com/{bucket_name}/{filename}"

def build_complete_json_structure(quran_data):
    """Build the complete JSON structure for all Quran words"""
    result = {}
    
    print("Generating complete word-by-word mapping...")
    total_words = 0
    
    for surah in quran_data['surahs']:
        surah_id = int(surah['surah_id'])
        surah_num = surah_id  # Keep as integer for consistency
        
        print(f"Processing Surah {surah_num:03d}...")
        result[surah_num] = {}
        
        for verse in surah['verses']:
            verse_id = verse['verse_id']
            verse_words = verse['verse_words']
            
            result[surah_num][verse_id] = {}
            
            # Generate all words for this verse
            for word_num in range(1, verse_words + 1):
                cloud_url = generate_cloud_url(surah_num, verse_id, word_num)
                result[surah_num][verse_id][word_num] = {
                    "word_number": word_num,
                    "cloud_url": cloud_url
                }
                total_words += 1
        
        print(f"  Surah {surah_num:03d}: {len(result[surah_num])} verses, {sum(len(result[surah_num][v]) for v in result[surah_num])} words")
    
    print(f"\nTotal words generated: {total_words}")
    return result

def validate_complete_structure(quran_data, result):
    """Validate the complete generated structure"""
    print("\nValidating complete structure...")
    
    total_expected_words = 0
    total_actual_words = 0
    
    for surah in quran_data['surahs']:
        surah_id = int(surah['surah_id'])
        if surah_id in result:
            surah_expected_words = surah['total_words']
            surah_actual_words = sum(len(result[surah_id][v]) for v in result[surah_id])
            
            total_expected_words += surah_expected_words
            total_actual_words += surah_actual_words
            
            if surah_expected_words == surah_actual_words:
                print(f"✓ Surah {surah_id:03d}: {surah_actual_words} words (correct)")
            else:
                print(f"✗ Surah {surah_id:03d}: Expected {surah_expected_words}, got {surah_actual_words}")
    
    print(f"\nTotal validation:")
    print(f"Expected words: {total_expected_words}")
    print(f"Actual words: {total_actual_words}")
    print(f"Match: {'✓' if total_expected_words == total_actual_words else '✗'}")

def save_json_structure(result, output_file='data/cloud_audio_mapping.json'):
    """Save the complete JSON structure to file"""
    print(f"\nSaving complete structure to {output_file}...")
    
    # Create data directory if it doesn't exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    # Get file size
    file_size = os.path.getsize(output_file)
    print(f"✓ File saved: {file_size:,} bytes ({file_size/1024/1024:.2f} MB)")

def print_sample_structure(result, max_surahs=2, max_verses=2, max_words=3):
    """Print a sample of the generated structure"""
    print(f"\nSample structure (first {max_surahs} surahs):")
    
    surahs_shown = 0
    for surah_num in sorted(result.keys()):
        if surahs_shown >= max_surahs:
            break
            
        print(f"Surah {surah_num:03d}:")
        verses_shown = 0
        
        for verse_num in sorted(result[surah_num].keys()):
            if verses_shown >= max_verses:
                break
                
            print(f"  Verse {verse_num:03d}:")
            words_shown = 0
            
            for word_num in sorted(result[surah_num][verse_num].keys()):
                if words_shown >= max_words:
                    break
                    
                word_data = result[surah_num][verse_num][word_num]
                print(f"    Word {word_num:03d}: {word_data['cloud_url']}")
                words_shown += 1
            
            if words_shown < len(result[surah_num][verse_num]):
                remaining = len(result[surah_num][verse_num]) - words_shown
                print(f"    ... and {remaining} more words")
            
            verses_shown += 1
        
        if verses_shown < len(result[surah_num]):
            remaining_verses = len(result[surah_num]) - verses_shown
            print(f"  ... and {remaining_verses} more verses")
        
        surahs_shown += 1

def main():
    """Main function to generate the complete JSON structure"""
    print("=== Complete Quran Word-by-Word Cloud Mapping Generator ===")
    print("Generating mapping for ALL Quran words from 001_001_001 to 114_006_003")
    print()
    
    # Load Quran data
    print("Loading Quran data...")
    quran_data = load_quran_data()
    print(f"✓ Loaded data for {len(quran_data['surahs'])} surahs")
    
    # Generate complete structure
    result = build_complete_json_structure(quran_data)
    
    # Validate structure
    validate_complete_structure(quran_data, result)
    
    # Save to file
    save_json_structure(result)
    
    # Print sample
    print_sample_structure(result)
    
    print(f"\n=== Generation Complete ===")
    print(f"Generated mapping for {len(result)} surahs")
    print(f"All words mapped from 001_001_001 to 114_006_003")
    print(f"Cloud URLs follow pattern: https://storage.googleapis.com/islamnow/quran/word-by-word/XXX_XXX_XXX.mp3")

if __name__ == "__main__":
    main()
