import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';
import './FundFlow.css';

const FundFlow = ({ flows }) => {
  const containerRef = useRef();

  useEffect(() => {
    if (!containerRef.current || flows.length === 0) return;

    const container = d3.select(containerRef.current);
    container.selectAll("*").remove();

    const width = containerRef.current.clientWidth;
    const height = 200;

    const svg = container.append('svg')
      .attr('width', width)
      .attr('height', height);

    // Create particle system
    const particles = [];
    flows.forEach((flow, i) => {
      for (let j = 0; j < 5; j++) {
        particles.push({
          id: `${i}-${j}`,
          x: (width / flows.length) * i + Math.random() * 50,
          y: height / 2 + (Math.random() - 0.5) * 50,
          vx: (Math.random() - 0.5) * 2,
          vy: (Math.random() - 0.5) * 2,
          color: flow.type === 'reward' ? '#10b981' : '#ef4444',
          opacity: 0.7
        });
      }
    });

    // Draw flow arrows
    flows.forEach((flow, i) => {
      const x = (width / (flows.length + 1)) * (i + 1);
      const y = height / 2;

      // Arrow
      svg.append('defs').append('marker')
        .attr('id', `arrow-${i}`)
        .attr('markerWidth', 10)
        .attr('markerHeight', 10)
        .attr('refX', 9)
        .attr('refY', 3)
        .attr('orient', 'auto')
        .append('path')
        .attr('d', 'M0,0 L0,6 L9,3 z')
        .attr('fill', flow.type === 'reward' ? '#10b981' : '#ef4444');

      // Line
      svg.append('line')
        .attr('x1', x - 30)
        .attr('y1', y)
        .attr('x2', x + 30)
        .attr('y2', y)
        .attr('stroke', flow.type === 'reward' ? '#10b981' : '#ef4444')
        .attr('stroke-width', 3)
        .attr('marker-end', `url(#arrow-${i})`)
        .attr('opacity', 0.6);

      // Amount label
      svg.append('text')
        .attr('x', x)
        .attr('y', y - 15)
        .attr('text-anchor', 'middle')
        .attr('fill', '#ffffff')
        .attr('font-size', '12px')
        .attr('font-weight', 'bold')
        .text(flow.amount);
    });

    // Animate particles
    const particleElements = svg.selectAll('circle.particle')
      .data(particles)
      .enter()
      .append('circle')
      .attr('class', 'particle')
      .attr('r', 3)
      .attr('fill', d => d.color)
      .attr('opacity', d => d.opacity);

    function animate() {
      particleElements
        .attr('cx', d => {
          d.x += d.vx;
          if (d.x < 0 || d.x > width) d.vx *= -1;
          return d.x;
        })
        .attr('cy', d => {
          d.y += d.vy;
          if (d.y < 0 || d.y > height) d.vy *= -1;
          return d.y;
        });

      requestAnimationFrame(animate);
    }

    animate();

  }, [flows]);

  return (
    <div className="fund-flow" ref={containerRef}>
      {flows.length === 0 && (
        <div className="empty-state">暂无资金流动</div>
      )}
    </div>
  );
};

export default FundFlow;

