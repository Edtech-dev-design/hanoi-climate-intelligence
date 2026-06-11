#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <vector>
#include <cmath>
#include <algorithm>
#include <string>

namespace py = pybind11;

struct DistrictParams {
    double green;
    double concrete;
    double density;
    double traffic;
    double water_dist;
};

// High-speed numerical approximation of PM2.5 and UHI
std::pair<double, double> predict_climate_metrics_cpp(const DistrictParams& p) {
    double pred_pm25 = 35.0 - 0.48 * p.green + 0.001 * p.density + 0.16 * p.traffic + 0.09 * p.concrete + 0.15 * p.water_dist;
    pred_pm25 = std::max(5.0, std::min(100.0, pred_pm25));
    
    double pred_uhi = 3.2 - 0.08 * p.green + 0.038 * p.concrete + 0.00005 * p.density + 0.015 * p.traffic - 0.08 * (15.0 - p.water_dist);
    pred_uhi = std::max(0.1, std::min(6.5, pred_uhi));
    
    return {pred_pm25, pred_uhi};
}

// Multi-objective regional optimization engine in C++
// zone_type: "core", "transition", "suburban"
// target_type: "health", "net_zero", "sponge_city"
py::dict optimize_district_regional_cpp(
    std::string zone_type,
    std::string target_type,
    double base_green,
    double base_concrete,
    double base_density,
    double base_traffic,
    double base_water
) {
    // Determine regional bounds and targets
    double max_green = 55.0;
    double cost_multiplier_concrete = 1.0;
    double target_pm25 = 10.0;
    double target_uhi = 1.2;
    
    if (zone_type == "core") {
        max_green = 40.0;
        cost_multiplier_concrete = 2.0; // Core urban land is extremely expensive to de-concretize
        target_pm25 = 15.0; // WHO Interim Target 3
        target_uhi = 1.8;
    } else if (zone_type == "suburban") {
        max_green = 75.0;
        cost_multiplier_concrete = 0.8; // Suburban land is cheap and easy to restore
        target_pm25 = 5.0; // WHO Guideline limit
        target_uhi = 0.5;
    }
    
    // Override targets based on scenario goals
    if (target_type == "net_zero") {
        target_pm25 = std::min(target_pm25, 8.0);
        target_uhi = std::min(target_uhi, 0.6);
    } else if (target_type == "sponge_city") {
        target_pm25 = std::min(target_pm25, 12.0);
        target_uhi = std::min(target_uhi, 1.0);
    }
    
    double w_pm25 = 2.0;
    double w_uhi = 12.0;
    double w_cost = 0.06;
    
    if (target_type == "net_zero") {
        w_pm25 = 1.0; w_uhi = 15.0; w_cost = 0.04;
    } else if (target_type == "sponge_city") {
        w_pm25 = 0.6; w_uhi = 6.0; w_cost = 0.08;
    }
    
    double best_score = 1e12;
    double opt_green = base_green;
    double opt_concrete = base_concrete;
    double opt_traffic = base_traffic;
    double opt_pm25 = 0.0;
    double opt_uhi = 0.0;
    double opt_cost = 0.0;
    
    // Hill-climb search space
    // Search step size 0.5
    for (double g = base_green; g <= max_green; g += 1.0) {
        for (double c = 10.0; c <= base_concrete; c += 1.0) {
            for (double t = 10.0; t <= base_traffic; t += 1.0) {
                DistrictParams p{g, c, base_density, t, base_water};
                auto res = predict_climate_metrics_cpp(p);
                double pm = res.first;
                double uhi = res.second;
                
                // Costs: 1% green = 25m, 1% concrete reduction = 85m * multiplier, 1% traffic reduction = 45m (all in Billion VND/10ha)
                double green_cost = std::max(0.0, g - base_green) * 25.0 * 10.0 / 1000.0;
                double concrete_cost = std::max(0.0, base_concrete - c) * 85.0 * cost_multiplier_concrete * 10.0 / 1000.0;
                double traffic_cost = std::max(0.0, base_traffic - t) * 45.0 * 10.0 / 1000.0;
                double total_cost = green_cost + concrete_cost + traffic_cost;
                
                double score = w_pm25 * std::pow(std::max(0.0, pm - target_pm25), 2) +
                               w_uhi * std::pow(std::max(0.0, uhi - target_uhi), 2) +
                               w_cost * total_cost;
                               
                if (score < best_score) {
                    best_score = score;
                    opt_green = g;
                    opt_concrete = c;
                    opt_traffic = t;
                    opt_pm25 = pm;
                    opt_uhi = uhi;
                    opt_cost = total_cost;
                }
            }
        }
    }
    
    // Return dictionary to Python
    py::dict result;
    result["green"] = std::round(opt_green * 10.0) / 10.0;
    result["concrete"] = std::round(opt_concrete * 10.0) / 10.0;
    result["density"] = std::round(base_density);
    result["traffic"] = std::round(opt_traffic * 10.0) / 10.0;
    result["water_dist"] = std::round(base_water * 10.0) / 10.0;
    result["pm25"] = std::round(opt_pm25 * 10.0) / 10.0;
    result["uhi"] = std::round(opt_uhi * 100.0) / 100.0;
    result["estimated_cost_billiard"] = std::round(opt_cost * 100.0) / 100.0;
    result["pm25_reduction"] = std::round((base_density * 0.0001 + (base_concrete - opt_concrete) * 0.1) * 10.0) / 10.0;
    
    return result;
}

PYBIND11_MODULE(hanoi_climate_opt_cpp, m) {
    m.doc() = "VNU Hanoi Climate Optimization High-Speed C++ Module";
    py::class_<DistrictParams>(m, "DistrictParams")
        .def(py::init<double, double, double, double, double>())
        .def_readwrite("green", &DistrictParams::green)
        .def_readwrite("concrete", &DistrictParams::concrete)
        .def_readwrite("density", &DistrictParams::density)
        .def_readwrite("traffic", &DistrictParams::traffic)
        .def_readwrite("water_dist", &DistrictParams::water_dist);
        
    m.def("predict_climate_metrics", &predict_climate_metrics_cpp, "Predict PM2.5 and UHI metrics");
    m.def("optimize_district_regional", &optimize_district_regional_cpp, "Run district regional parameters optimization");
}
