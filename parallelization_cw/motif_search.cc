/*
 * Программа для поиска мотивов в ChIP-seq последовательностях
 * Использует MPI для распределения данных между процессами
 * и OpenMP для параллелизации внутри процесса
 *
 * Компиляция: mpic++ -fopenmp -O3 motif_search.cpp -o motif_search
 * Запуск: mpirun -np 4 ./motif_search FoxA2_5000_fst.txt
 * FoxA2_major_30_mot.mot.txt
 */

#include <algorithm>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <mpi.h>
#include <omp.h>
#include <sstream>
#include <string>
#include <vector>

using namespace std;

map<char, string> IUPAC_CODE = {
    {'A', "A"},   {'T', "T"},   {'G', "G"},   {'C', "C"},   {'R', "AG"},
    {'Y', "TC"},  {'M', "AC"},  {'K', "GT"},  {'W', "AT"},  {'S', "GC"},
    {'B', "TGC"}, {'H', "ATC"}, {'V', "AGC"}, {'D', "ATG"}, {'N', "ATGC"}};

struct Motif {
    string pattern;
    double freq;
    double score1;
    double score2;
};

struct Sequence {
    string header;
    string data;
};

void saveTime(size_t np, size_t n_omp, double time) {
    ofstream file("time.txt", ios::app);
    file << np << "\t\t" << n_omp << "\t\t" << time << endl;
    file.close();
}

bool matches(char nucleotide, char iupac_char) {
    if (IUPAC_CODE.find(iupac_char) == IUPAC_CODE.end()) {
        return false;
    }
    string allowed = IUPAC_CODE[iupac_char];
    return allowed.find(nucleotide) != string::npos;
}

bool findMotifInSequence(const string &sequence, const string &motif) {
    int seq_len = sequence.length();
    int motif_len = motif.length();

    if (motif_len > seq_len)
        return false;

    for (int i = 0; i <= seq_len - motif_len; i++) {
        bool match = true;
        for (int j = 0; j < motif_len; j++) {
            if (!matches(sequence[i + j], motif[j])) {
                match = false;
                break;
            }
        }
        if (match)
            return true;
    }
    return false;
}

vector<Motif> readMotifs(const string &filename) {
    vector<Motif> motifs;
    ifstream file(filename);
    string line;

    while (getline(file, line)) {
        // Убираем \r если есть
        if (!line.empty() && line[line.length() - 1] == '\r') {
            line = line.substr(0, line.length() - 1);
        }

        if (line.empty())
            continue;

        istringstream iss(line);
        Motif m;
        iss >> m.pattern >> m.freq >> m.score1 >> m.score2;
        motifs.push_back(m);
    }

    file.close();
    return motifs;
}

vector<Sequence> readSequences(const string &filename) {
    vector<Sequence> sequences;
    ifstream file(filename);
    string line;
    Sequence current_seq;

    while (getline(file, line)) {
        // Убираем \r если есть
        if (!line.empty() && line[line.length() - 1] == '\r') {
            line = line.substr(0, line.length() - 1);
        }

        if (line.empty()) {
            if (!current_seq.data.empty()) {
                sequences.push_back(current_seq);
                current_seq = Sequence();
            }
        } else if (line[0] == '>') {
            if (!current_seq.data.empty()) {
                sequences.push_back(current_seq);
            }
            current_seq = Sequence();
            current_seq.header = line;
            current_seq.data = "";
        } else {
            current_seq.data += line;
        }
    }

    if (!current_seq.data.empty()) {
        sequences.push_back(current_seq);
    }

    file.close();
    return sequences;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);

    int world_rank, world_size;
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);
    MPI_Comm_size(MPI_COMM_WORLD, &world_size);

    if (argc != 3) {
        if (world_rank == 0) {
            cerr << "Usage: " << argv[0] << " <sequences_file> <motifs_file>"
                 << endl;
        }
        MPI_Finalize();
        return 1;
    }

    string seq_file = argv[1];
    string motif_file = argv[2];

    vector<Sequence> all_sequences;
    vector<Motif> motifs;

    double start_time = MPI_Wtime();

    if (world_rank == 0) {
        cout << "Reading sequences from " << seq_file << "..." << endl;
        all_sequences = readSequences(seq_file);
        cout << "Total sequences: " << all_sequences.size() << endl;

        cout << "Reading motifs from " << motif_file << "..." << endl;
        motifs = readMotifs(motif_file);
        cout << "Total motifs: " << motifs.size() << endl;
    }

    int num_motifs = motifs.size();
    MPI_Bcast(&num_motifs, 1, MPI_INT, 0, MPI_COMM_WORLD);

    if (world_rank != 0) {
        motifs.resize(num_motifs);
    }

    for (int i = 0; i < num_motifs; i++) {
        char pattern_buf[100];
        int pattern_len;

        if (world_rank == 0) {
            strcpy(pattern_buf, motifs[i].pattern.c_str());
            pattern_len = motifs[i].pattern.length();
        }

        MPI_Bcast(&pattern_len, 1, MPI_INT, 0, MPI_COMM_WORLD);
        MPI_Bcast(pattern_buf, pattern_len + 1, MPI_CHAR, 0, MPI_COMM_WORLD);

        if (world_rank != 0) {
            motifs[i].pattern = string(pattern_buf);
        }

        MPI_Bcast(&motifs[i].freq, 1, MPI_DOUBLE, 0, MPI_COMM_WORLD);
        MPI_Bcast(&motifs[i].score1, 1, MPI_DOUBLE, 0, MPI_COMM_WORLD);
        MPI_Bcast(&motifs[i].score2, 1, MPI_DOUBLE, 0, MPI_COMM_WORLD);
    }

    int total_sequences = all_sequences.size();
    MPI_Bcast(&total_sequences, 1, MPI_INT, 0, MPI_COMM_WORLD);

    int sequences_per_process = total_sequences / world_size;
    int remainder = total_sequences % world_size;

    int start_idx =
        world_rank * sequences_per_process + min(world_rank, remainder);
    int end_idx =
        start_idx + sequences_per_process + (world_rank < remainder ? 1 : 0);

    vector<Sequence> local_sequences;
    if (world_rank == 0) {
        local_sequences.assign(all_sequences.begin() + start_idx,
                               all_sequences.begin() + end_idx);

        for (int proc = 1; proc < world_size; proc++) {
            int proc_start =
                proc * sequences_per_process + min(proc, remainder);
            int proc_end =
                proc_start + sequences_per_process + (proc < remainder ? 1 : 0);
            int proc_count = proc_end - proc_start;

            MPI_Send(&proc_count, 1, MPI_INT, proc, 0, MPI_COMM_WORLD);

            for (int i = proc_start; i < proc_end; i++) {
                int header_len = all_sequences[i].header.length();
                int data_len = all_sequences[i].data.length();

                MPI_Send(&header_len, 1, MPI_INT, proc, 0, MPI_COMM_WORLD);
                MPI_Send(all_sequences[i].header.c_str(), header_len, MPI_CHAR,
                         proc, 0, MPI_COMM_WORLD);
                MPI_Send(&data_len, 1, MPI_INT, proc, 0, MPI_COMM_WORLD);
                MPI_Send(all_sequences[i].data.c_str(), data_len, MPI_CHAR,
                         proc, 0, MPI_COMM_WORLD);
            }
        }
    } else {
        int local_count;
        MPI_Recv(&local_count, 1, MPI_INT, 0, 0, MPI_COMM_WORLD,
                 MPI_STATUS_IGNORE);

        for (int i = 0; i < local_count; i++) {
            int header_len, data_len;
            char header_buf[1000], data_buf[10000];

            MPI_Recv(&header_len, 1, MPI_INT, 0, 0, MPI_COMM_WORLD,
                     MPI_STATUS_IGNORE);
            MPI_Recv(header_buf, header_len, MPI_CHAR, 0, 0, MPI_COMM_WORLD,
                     MPI_STATUS_IGNORE);
            header_buf[header_len] = '\0';

            MPI_Recv(&data_len, 1, MPI_INT, 0, 0, MPI_COMM_WORLD,
                     MPI_STATUS_IGNORE);
            MPI_Recv(data_buf, data_len, MPI_CHAR, 0, 0, MPI_COMM_WORLD,
                     MPI_STATUS_IGNORE);
            data_buf[data_len] = '\0';

            Sequence seq;
            seq.header = string(header_buf);
            seq.data = string(data_buf);
            local_sequences.push_back(seq);
        }
    }

    cout << "Process " << world_rank << " processing " << local_sequences.size()
         << " sequences" << endl;

    vector<int> local_matches(num_motifs, 0);

#pragma omp parallel
    {
        vector<int> thread_matches(num_motifs, 0);

#pragma omp for schedule(dynamic)
        for (size_t i = 0; i < local_sequences.size(); i++) {
            const string &seq = local_sequences[i].data;

            for (int m = 0; m < num_motifs; m++) {
                if (findMotifInSequence(seq, motifs[m].pattern)) {
                    thread_matches[m]++;
                    break; // Достаточно одного совпадения
                }
            }
        }

#pragma omp critical
        {
            for (int m = 0; m < num_motifs; m++) {
                local_matches[m] += thread_matches[m];
            }
        }
    }

    vector<int> global_matches(num_motifs, 0);
    MPI_Reduce(local_matches.data(), global_matches.data(), num_motifs, MPI_INT,
               MPI_SUM, 0, MPI_COMM_WORLD);

    double end_time = MPI_Wtime();

    if (world_rank == 0) {
        cout << "\n========== RESULTS ==========\n" << endl;
        cout << "Motif\t\tMatches\tFrequency" << endl;
        cout << "-----\t\t-------\t---------" << endl;

        for (int i = 0; i < num_motifs; i++) {
            double frequency = (double)global_matches[i] / total_sequences;
            cout << motifs[i].pattern << "\t" << global_matches[i] << "\t"
                 << fixed << frequency << endl;
        }

        cout << "\nTotal sequences: " << total_sequences << endl;
        cout << "Execution time: " << (end_time - start_time) << " seconds"
             << endl;
        cout << "Number of MPI processes: " << world_size << endl;
        cout << "Number of OpenMP threads per process: "
             << omp_get_max_threads() << endl;

        saveTime(world_size, omp_get_max_threads(), end_time - start_time);
    }

    MPI_Finalize();
    return 0;
}
