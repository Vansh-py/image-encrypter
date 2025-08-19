from PIL import Image
import numpy as np

EOF_MARKER = "0010101001010100"  # 16-bit EOF marker

def encode_image(image_path: str, binary_data: bytes, output_path: str):
    """Embed binary data in image LSBs"""
    img = Image.open(image_path)
    pixels = np.array(img)
    
    # Convert data to binary string
    bin_data = ''.join(format(byte, '08b') for byte in binary_data) + EOF_MARKER
    data_index = 0
    
    # Embed in LSBs
    for row in range(pixels.shape[0]):
        for col in range(pixels.shape[1]):
            for color in range(3):  # RGB channels
                if data_index < len(bin_data):
                    # Replace LSB
                    pixels[row, col, color] = (pixels[row, col, color] & 0xFE) | int(bin_data[data_index])
                    data_index += 1
                else:
                    break
            else:
                continue
            break
        else:
            continue
        break
    
    Image.fromarray(pixels).save(output_path, "PNG")

def decode_image(image_path: str) -> bytes:
    """Extract binary data from image LSBs"""
    img = Image.open(image_path)
    pixels = np.array(img)
    binary_str = ""
    eof_len = len(EOF_MARKER)
    
    # Extract LSBs
    for row in pixels:
        for pixel in row:
            for color_val in pixel[:3]:  # Only RGB
                binary_str += str(color_val & 1)
                if len(binary_str) >= eof_len and binary_str[-eof_len:] == EOF_MARKER:
                    # Remove the EOF marker and convert to bytes
                    binary_str = binary_str[:-eof_len]
                    # Convert binary string to bytes
                    byte_array = bytearray()
                    for i in range(0, len(binary_str), 8):
                        byte = binary_str[i:i+8]
                        byte_array.append(int(byte, 2))
                    return bytes(byte_array)
    return b""