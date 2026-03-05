ASM = nasm

SRC_DIR=src                                                       
BUILD_DIR=build   

																                                        
$(BUILD_DIR)/main_floppy.img: $(BUILD_DIR)/main.bin            
	cp $(BUILD_DIR)/main.bin $(BUILD_DIR)/main_floppy.img      
    truncate -s 1440k $(BUILD_DIR)/main_floppy.img              
																																													                                                                     
$(BUILD_DIR)/main.bin: $(SRC_DIR/main.asm)                      
$(ASM) src/main.asm -f bin -o build/main.bin                                                                                                                                                                                                                                                                                                                                                                         Makefile + (4,15) | ft:makefile | unix | utf                        The file on disk has changed. Reload file? (
