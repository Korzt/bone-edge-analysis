# Product Vision

## Purpose

Bone Edge Analysis provides computer vision tools for analysing bone X-ray images. It enables users to detect bone edges, extract contours, identify circular structures (joint heads), segment bone regions, and measure geometric relationships between bone features.

The project solves the problem of manually interpreting bone geometry from X-ray images by providing automated, repeatable analysis pipelines.

## Intended Users

### Primary

- **Researchers**: Computer vision and medical imaging researchers exploring bone analysis techniques
- **Biomedical engineers**: Engineers developing tools for orthopaedic measurement and assessment

### Secondary

- **Medical imaging analysts**: Professionals who need repeatable geometric measurements from bone X-rays
- **Students**: Learning computer vision techniques applied to medical imaging

### Future

- **Non-technical users**: Clinicians or technicians who need simple, guided workflows for bone measurement (requires UI development)

## Goals

- Provide reusable, well-tested computer vision components for bone image analysis
- Enable comparison of multiple algorithms on the same image
- Support automated geometric measurement (distances, angles, alignment)
- Allow pipeline composition: preprocessing → detection → measurement → export
- Produce reproducible results with configurable parameters

## Future Workflow

```
User selects X-ray image
    ↓
User selects analysis type (edge detection, contour, circle, segmentation, measurement)
    ↓
System executes processing pipeline with configured parameters
    ↓
Results displayed (image overlay, measurements, comparison)
    ↓
Measurements exported (CSV, JSON, annotated image)
```

The specific interface (CLI, desktop, web) is not yet determined.

## Non-goals

- **Medical diagnosis**: This project does not provide clinical diagnoses or treatment recommendations
- **Clinical decision making**: Results are for measurement and analysis, not for direct medical decisions
- **DICOM integration**: Not a PACS system or DICOM viewer (though DICOM support could be added later)
- **Real-time processing**: Not designed for live video or real-time surgical guidance
- **FDA/CE compliance**: Not a regulated medical device
- **General-purpose image editing**: Not a photo editor; focused specifically on bone structure analysis
