#!/bin/bash
# Скрипт для запуска программы с различными конфигурациями

# Удалить предыдущие результаты time.txt если они есть и создать пустой time.txt
rm -f time.txt
touch time.txt

echo "== Тест 1: 1 MPI процесс, 1 OpenMP поток ==="
export OMP_NUM_THREADS=1
mpirun -np 1 ./motif_search FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

echo ""
echo "=== Тест 2: 2 MPI процесса, 1 OpenMP поток ==="
export OMP_NUM_THREADS=1
mpirun -np 2 ./motif_search FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

echo ""
echo "=== Тест 3: 1 MPI процесса, 2 OpenMP поток ==="
export OMP_NUM_THREADS=2
mpirun -np 1 ./motif_search FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

echo "=== Тест 4: 2 MPI процесса, 2 OpenMP потока ==="
export OMP_NUM_THREADS=2
mpirun -np 2 ./motif_search FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

echo ""
echo "=== Тест 5: 4 MPI процесса, 2 OpenMP потока ==="
export OMP_NUM_THREADS=2
mpirun -np 4 ./motif_search FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

echo ""
echo "=== Тест 6: 2 MPI процессов, 4 OpenMP потока ==="
export OMP_NUM_THREADS=4
mpirun -np 2 ./motif_search FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

echo ""
echo "=== Тест 7: 4 MPI процесса, 4 OpenMP потока ==="
export OMP_NUM_THREADS=4
mpirun -np 4 ./motif_search FoxA2_5000_fst.txt FoxA2_major_30_mot.txt

# Вывести результаты по времени
echo ""
echo "=== Результаты скорости выполнения ==="
echo -e "MPI процессов\tOMP потоков\tВремя"
cat time.txt