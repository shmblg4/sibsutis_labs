# Makefile для проекта поиска мотивов в ChIP-seq данных

CXX = mpic++
CXXFLAGS = -fopenmp -O3 -std=c++11 -Wall
TARGET = motif_search
SOURCE = motif_search.cc

all: $(TARGET)

$(TARGET): $(SOURCE)
	$(CXX) $(CXXFLAGS) $(SOURCE) -o $(TARGET)

clean:
	rm -f $(TARGET)

run: $(TARGET)
	mpirun -np 4 ./$(TARGET) FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

test: $(TARGET)
	mpirun -np 2 ./$(TARGET) FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

.PHONY: all clean run test
